import os
import time
import torch
import numpy as np
import random
from datasets import load_from_disk
from pathlib import Path
def set_seed(seed):
    """Set random seeds for reproducibility."""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False

def process_dataset(path_to_dataset, output_dir, model_func, report_dir, model_instance):
    """Run predictions on dataset with a given model and save results."""
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(report_dir, exist_ok=True)

    hf_dataset = load_from_disk(path_to_dataset)
    test_set = hf_dataset['test']

    predictions_count = 0
    error_count = 0
    start_time = time.time()
    errors = []

    print("starting dataset processing loop...")

    all_img_names = test_set['img_name']

    # fichiers déjà générés
    existing_files = set(os.listdir(output_dir))

    # noms txt correspondant aux images du dataset
    all_corresponding_file_names = {
        f"{Path(img_name).stem}.txt" for img_name in all_img_names
    }

    # intersection = déjà traités
    already_done = existing_files.intersection(all_corresponding_file_names)


    for i in range(len(test_set)):

        img_name = test_set.select([i])['img_name'][0]
        output_name = f"{Path(img_name).stem}.txt"

        # skip avant prédiction
        if output_name in already_done:
            print(f"Skipping {img_name}, already exists.")
            continue

        image = test_set.select([i])['image'][0]
        prediction, error = model_func(image, model_instance)
        print(f"Prediction: {prediction}, Error: {error}")
        if prediction is not None:
            file_path = os.path.join(output_dir, f"{Path(img_name).stem}.txt")
            #check if the file exists in the output dir
            if os.path.exists(file_path):
                #skip
                print(f"Skipping {img_name}, already exists.")
                continue


            if prediction.startswith("$$") and prediction.endswith("$$"):
                pass  # good
            elif prediction.startswith("$") and prediction.endswith("$"):
                pass  # good
            else:
                prediction = f"$$ {prediction} $$"

            with open(file_path, 'w') as f:
                f.write(f"{prediction}")


            predictions_count += 1
        else:
            errors.append(f"Image: {img_name} Index {i} - Error: {error}")
            error_count += 1

    total_time = time.time() - start_time
    report_name = f"report_{int(time.time())}.txt"
    report_path = os.path.join(report_dir, report_name)

    with open(report_path, 'w') as report_file:
        report_file.write("Prediction Report\n")
        report_file.write("=================\n")
        report_file.write(f"Total Images Processed: {len(test_set)}\n")
        report_file.write(f"Successful Predictions: {predictions_count}\n")
        report_file.write(f"Errors Encountered: {error_count}\n")
        report_file.write(f"Total Time Taken: {total_time:.2f} seconds\n\n")

        if errors:
            report_file.write("Errors:\n")
            report_file.write("--------\n")
            for error in errors:
                report_file.write(error + "\n")

    print(f"Process complete. Report saved to {report_path}")



from typing import Optional
from PIL import Image
import requests
from io import BytesIO
import base64
import copy
import math


# Constants
MIN_PIXELS = 3136
MAX_PIXELS = 11289600
IMAGE_FACTOR = 28


def round_by_factor(number: int, factor: int) -> int:
    """Returns the closest integer to 'number' that is divisible by 'factor'."""
    return round(number / factor) * factor


def ceil_by_factor(number: int, factor: int) -> int:
    """Returns the smallest integer greater than or equal to 'number' that is divisible by 'factor'."""
    return math.ceil(number / factor) * factor


def floor_by_factor(number: int, factor: int) -> int:
    """Returns the largest integer less than or equal to 'number' that is divisible by 'factor'."""
    return math.floor(number / factor) * factor


# Inspired from https://github.com/QwenLM/Qwen2.5-VL/blob/main/qwen-vl-utils/src/qwen_vl_utils/vision_process.py
def fetch_image(
    image: Image.Image | str,
    min_pixels: Optional[int] = None,
    max_pixels: Optional[int] = None,
    resized_height: Optional[int] = None,
    resized_width: Optional[int] = None,
) -> Image.Image:
    """Fetch and optionally resize an image.

    Args:
        image (Image.Image | str): Image to load. Can be a URL, file path, base64 string, or PIL Image.
        min_pixels (int, optional): The minimum number of pixels for the resized image. Defaults to None.
        max_pixels (int, optional): The maximum number of pixels for the resized image. Defaults to None.
        resized_height (int, optional): The desired height for the resized image. Defaults to None.
        resized_width (int, optional): The desired width for the resized image. Defaults to None.

    Raises:
        ValueError: If the image input is unrecognized.

    Returns:
        Image.Image: The processed PIL Image object.
    """
    assert image is not None, f"image not found, maybe input format error: {image}"

    image_obj = load_image(image)
    if image_obj is None:
        raise ValueError(
            f"Unrecognized image input, support local path, http url, base64 and PIL.Image, got {image}"
        )

    image = to_rgb(image_obj)
    image = resize_image(
        image,
        min_pixels=min_pixels,
        max_pixels=max_pixels,
        resized_height=resized_height,
        resized_width=resized_width,
    )
    return image


def to_rgb(pil_image: Image.Image) -> Image.Image:
    if pil_image.mode == "RGBA":
        white_background = Image.new("RGB", pil_image.size, (255, 255, 255))
        white_background.paste(
            pil_image, mask=pil_image.split()[3]
        )  # Use alpha channel as mask
        return white_background
    else:
        return pil_image.convert("RGB")


def load_image(image: str | Image.Image) -> Image.Image:
    """Load an image from a URL, file path, base64 string, or PIL Image.

    Args:
        image (str | Image.Image): The image to load. Can be a URL, file path, base64 string, or PIL Image.

    Returns:
        Image.Image: The loaded PIL Image object.
    """
    if isinstance(image, Image.Image):
        return image

    elif image.startswith("http://") or image.startswith("https://"):
        # fix memory leak issue while using BytesIO
        with requests.get(image, stream=True) as response:
            response.raise_for_status()
            with BytesIO(response.content) as bio:
                return copy.deepcopy(Image.open(bio))

    elif image.startswith("file://"):
        return Image.open(image[7:])

    elif image.startswith("data:image"):
        if "base64," in image:
            _, base64_data = image.split("base64,", 1)
            data = base64.b64decode(base64_data)
            # fix memory leak issue while using BytesIO
            with BytesIO(data) as bio:
                return copy.deepcopy(Image.open(bio))

    return Image.open(image)


def smart_resize(
    height: int,
    width: int,
    factor: int = 28,
    min_pixels: int = 3136,
    max_pixels: int = 11289600,
):
    """Rescales the image so that the following conditions are met:
    1. Both dimensions (height and width) are divisible by 'factor'.
    2. The total number of pixels is within the range ['min_pixels', 'max_pixels'].
    3. The aspect ratio of the image is maintained as closely as possible.

    Args:
        height (int): Height of the image.
        width (int): Width of the image.
        factor (int, optional): The factor by which both dimensions should be divisible. Defaults to 28.
        min_pixels (int, optional): The minimum number of pixels for the resized image. Defaults to 3136.
        max_pixels (int, optional): The maximum number of pixels for the resized image. Defaults to 11289600.

    Raises:
        ValueError: _description_

    Returns:
        _type_: _description_
    """
    if max(height, width) / min(height, width) > 200:
        raise ValueError(
            f"absolute aspect ratio must be smaller than 200, got {max(height, width) / min(height, width)}"
        )
    h_bar = max(factor, round_by_factor(height, factor))
    w_bar = max(factor, round_by_factor(width, factor))
    if h_bar * w_bar > max_pixels:
        beta = math.sqrt((height * width) / max_pixels)
        h_bar = max(factor, floor_by_factor(height / beta, factor))
        w_bar = max(factor, floor_by_factor(width / beta, factor))
    elif h_bar * w_bar < min_pixels:
        beta = math.sqrt(min_pixels / (height * width))
        h_bar = ceil_by_factor(height * beta, factor)
        w_bar = ceil_by_factor(width * beta, factor)
        if h_bar * w_bar > max_pixels:  # max_pixels first to control the token length
            beta = math.sqrt((h_bar * w_bar) / max_pixels)
            h_bar = max(factor, floor_by_factor(h_bar / beta, factor))
            w_bar = max(factor, floor_by_factor(w_bar / beta, factor))
    return h_bar, w_bar


def resize_image(
    image: Image.Image,
    min_pixels: Optional[int] = None,
    max_pixels: Optional[int] = None,
    resized_height: Optional[int] = None,
    resized_width: Optional[int] = None,
) -> Image.Image:
    """Resize an image based on specified dimensions or pixel constraints.

    Args:
        image (Image.Image): The input PIL Image to be resized.
        min_pixels (int, optional): The minimum number of pixels for the resized image. Defaults to None.
        max_pixels (int, optional): The maximum number of pixels for the resized image. Defaults to None.
        resized_height (int, optional): The desired height for the resized image. Defaults to None.
        resized_width (int, optional): The desired width for the resized image. Defaults to None.

    Returns:
        Image.Image: The resized PIL Image.
    """
    if resized_height and resized_width:
        resized_height, resized_width = smart_resize(
            resized_height,
            resized_width,
            factor=IMAGE_FACTOR,
        )
        assert (
            resized_height > 0 and resized_width > 0
        ), f"resized_height: {resized_height}, resized_width: {resized_width}, min_pixels: {min_pixels}, max_pixels:{max_pixels}, width: {width}, height:{height}, "
        return image.resize((resized_width, resized_height))

    elif min_pixels or max_pixels:
        width, height = image.size
        if not min_pixels:
            min_pixels = MIN_PIXELS
        if not max_pixels:
            max_pixels = MAX_PIXELS
        resized_height, resized_width = smart_resize(
            height,
            width,
            factor=IMAGE_FACTOR,
            min_pixels=min_pixels,
            max_pixels=max_pixels,
        )
        assert (
            resized_height > 0 and resized_width > 0
        ), f"resized_height: {resized_height}, resized_width: {resized_width}, min_pixels: {min_pixels}, max_pixels:{max_pixels}, width: {width}, height:{height}, "
        return image.resize((resized_width, resized_height))

    return image


def PILimage_to_base64(image: Image.Image, format="PNG") -> str:
    """Convert a PIL Image to a base64-encoded string.

    Args:
        image (Image.Image): The input PIL Image to be converted.
        format (str, optional): Format to save the image in. Defaults to 'PNG'.

    Returns:
        _type_: A base64-encoded string representing the image.
    """
    buffered = BytesIO()
    image.save(buffered, format=format)
    base64_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
    return f"data:image/{format.lower()};base64,{base64_str}"

from pathlib import Path

def get_image_name(image: str) -> str:
    """Extract the image name from a given image path or URL.

    Args:
        image (str): The image path or URL.

    Returns:
        str: The extracted image name without extension.
    """
    if image.startswith("http://") or image.startswith("https://"):
        image_name = Path(image.split("/")[-1]).stem
    elif image.startswith("file://"):
        image_name = Path(image[7:].split("/")[-1]).stem
    elif image.startswith("data:image"):
        image_name = "base64_image"
    else:
        image_name = Path(image.split("/")[-1]).stem

    return image_name
