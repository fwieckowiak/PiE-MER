from transformers import VisionEncoderDecoderModel, AutoTokenizer
from datasets import load_from_disk
from torchvision import transforms
from PIL import Image
import torch
import sys
import os
import time
import numpy as np
import random

from utils import process_dataset, set_seed


def load_model():
    """Load and return the TexTeller model and tokenizer."""
    tokenizer = AutoTokenizer.from_pretrained("OleehyO/TexTeller")
    model = VisionEncoderDecoderModel.from_pretrained("OleehyO/TexTeller").to("cuda")
    model.eval()

    transform = transforms.Compose([
        transforms.Grayscale(num_output_channels=1),
        transforms.Resize((448, 448)),
        transforms.ToTensor(),
    ])

    return {"model": model, "tokenizer": tokenizer, "transform": transform}


def predict(image, model_bundle):
    """Predict LaTeX from an image using TexTeller."""
    model = model_bundle["model"]
    tokenizer = model_bundle["tokenizer"]
    transform = model_bundle["transform"]

    try:
        image_tensor = transform(image).unsqueeze(0).to("cuda")
        with torch.no_grad():
            generated_ids = model.generate(image_tensor, max_length=512)
        prediction = tokenizer.decode(generated_ids[0], skip_special_tokens=True)

        # clean LaTeX format
        prediction = f"$$ {prediction} $$"
        prediction = prediction.replace('$$ \\[', '$$').replace('\\] $$', '$$')

        return prediction, None

    except Exception as e:
        return None, str(e)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python texteller_model.py <path_to_dataset> <output_dir>")
        sys.exit(1)

    path_to_dataset = sys.argv[1]
    output_dir = sys.argv[2]
    report_dir = "reports"

    os.makedirs(report_dir, exist_ok=True)
    set_seed(42)

    model_instance = load_model()

    process_dataset(
        path_to_dataset=path_to_dataset,
        output_dir=output_dir,
        model_func=predict,
        report_dir=report_dir,
        model_instance=model_instance
    )
