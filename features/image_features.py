# %%
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from bench_MER_HF.utils import save_csv
from datasets import load_from_disk
import pandas as pd

from bench_MER_HF.tokenizer_latex import tokenize_latex_equation, get_latex_vocab
import tqdm
import numpy as np
import cv2
from PIL import Image

latex_vocab = get_latex_vocab()


def bag_of_latex_tokens(tokenized_eq):
    bag = [0] * len(latex_vocab)
    for token in tokenized_eq:
        if token in latex_vocab:
            bag[latex_vocab.index(token)] = 1
    return bag


def len_token(tokenized_eq):
    return len(tokenized_eq)


def len_char(raw_eq):
    return len(raw_eq)


def max_depth(raw_eq):
    depth = 0
    max_depth = 0
    for token in raw_eq:
        if token == "{":
            depth += 1
            max_depth = max(max_depth, depth)
        elif token == "}":
            depth -= 1
    return max_depth



def fetures_of_one_image(image):
    # return the width, height and ratio of the image
    width, height = image.size
    ratio = width / height

    # Convert to OpenCV image
    img_cv = np.array(image.convert("L"))  # grayscale
    _, binary = cv2.threshold(img_cv, 200, 255, cv2.THRESH_BINARY_INV)

    total_pixels = binary.shape[0] * binary.shape[1]
    black_pixels = np.sum(binary > 0)
    density = black_pixels / total_pixels

    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(binary)
    component_areas = stats[1:, cv2.CC_STAT_AREA]  # skip background

    avg_blob_area = np.mean(component_areas) if len(component_areas) > 0 else 0
    std_blob_area = np.std(component_areas) if len(component_areas) > 0 else 0
    total_ink_area = np.sum(component_areas)


    return [
        width, height, ratio,
        density, num_labels - 1, avg_blob_area,
        std_blob_area, total_ink_area
    ]


def generate_features(path_to_relevant_data):
    # Load dataset
    dataset = load_from_disk(path_to_relevant_data)
    test_set = dataset['test']
    L_files_in_dir = test_set['image']
    L_image_names = test_set['img_name']

    data_for_df = []

    # Iterate over images with tqdm for progress tracking
    for image, image_name in tqdm.tqdm(zip(L_files_in_dir, L_image_names), desc="Processing files", total=len(L_files_in_dir)):
        # Process one image
        row = fetures_of_one_image(image)  # Call your feature extraction function

        # Append the row with the file name
        data_for_df.append([image_name] + row)

    column_names = [
        'file_name',
        'feature_image_width',
        'feature_image_height',
        'feature_image_ratio',
        'feature_black_pixel_density',
        'feature_connected_components',
        'feature_avg_blob_area',
        'feature_std_blob_area',
        'feature_total_ink_area'
    ]
    df = pd.DataFrame(data_for_df, columns=column_names)

    return df


if __name__ == "__main__":
    """
    sys.argv[1]: path to the directory containing the relevant files
    sys.argv[2]: path to the directory where the output dataframe should be saved
    """
    # use sys.argv to get path to relevant data
    path_to_relevant_data = sys.argv[1]
    path_to_save_dir = sys.argv[2]
    df = generate_features(path_to_relevant_data)
    feature_type = "image"
    save_csv(df, feature_type, path_to_save_dir)


# %%
