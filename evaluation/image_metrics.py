import sys
import os

# Ajoute le dossier src au PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

import os
import pandas as pd
import numpy as np
import cv2
from scipy.spatial import distance
import distance
from bench_MER_HF.utils import save_csv
import sys
from torch.nn.functional import cosine_similarity
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor

# Global parameter for enabling/disabling multithreading
USE_MULTITHREADING = False

# # Initialize a pre-trained ResNet50 model for feature extraction (PyTorch)
# resnet_model = models.resnet50(pretrained=True)
# resnet_model.eval()  # Set the model to evaluation mode

# # Define image preprocessing transform for ResNet50
# resnet_preprocess = transforms.Compose([
#     transforms.Resize((224, 224)),
#     transforms.ToTensor(),
#     transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
# ])

def preprocess_image_general(image):
    """
    General preprocessing function to normalize images.
    Ensures all images are grayscale and resized to a standard size.

    Args:
        image (np.ndarray): Input image.

    Returns:
        np.ndarray: Normalized grayscale image as a numpy array.
    """
    # Convert to grayscale if needed
    if len(image.shape) == 3:  # Check if the image has color channels
        image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    return image

def my_exact_match(gt_array, pred_array):
    if gt_array.shape != pred_array.shape:
        return 0
    else:
        return 1 if (gt_array == pred_array).all() else 0

def calculate_metrics(gt_image, pred_image):
    """
    Calculate various metrics for evaluating similarity between ground truth and predicted images.
    """
    # Preprocess images
    gt_array = preprocess_image_general(gt_image)
    pred_array = preprocess_image_general(pred_image)

    # Exact match
    exact_match = my_exact_match(gt_array, pred_array)

    # Exact match ignoring vertical whitespace
    exact_match_ignore_whitespace = exact_match_without_vertical_whitespace(gt_array, pred_array)

    # Image Levenshtein distance
    lev_dist, max_len = img_edit_distance(gt_array, pred_array)
    lev_dist_normalized = lev_dist / max_len if max_len > 0 else 0

    img_pixel_dif, img_pixel_dif_normalized = img_pixel_difference(gt_array, pred_array)
    # Siamese ResNet50-based cosine similarity (commented for now)
    siamese_distance = 0  # siamese_resnet_cosine_distance(gt_image, pred_image)

    metrics = {
        "metric_image_exact_match": exact_match,
        "metric_image_exact_match_ignore_whitespace": exact_match_ignore_whitespace,
        "metric_image_levenshtein_distance": lev_dist,
        "metric_image_levenshtein_distance_normalized": lev_dist_normalized,
        "metric_image_levenshtein_max_length": max_len,
        "metric_image_siamese_resnet_cosine_distance": siamese_distance,
        "metric_image_pixel_difference": img_pixel_dif,
        "metric_image_pixel_difference_normalized": img_pixel_dif_normalized
    }

    return metrics

import numpy as np

def exact_match_without_vertical_whitespace(gt_array, pred_array):
    """
    Compare images ignoring vertical whitespace.
    """
    # Remove vertical whitespace (columns that are entirely white)
    def remove_whitespace(img):
        non_empty_columns = np.any(img < 255, axis=0)
        return img[:, non_empty_columns]

    gt_trimmed = remove_whitespace(gt_array)
    pred_trimmed = remove_whitespace(pred_array)

    # Check shapes first, then compare contents
    if gt_trimmed.shape == pred_trimmed.shape:
        return 1 if np.array_equal(gt_trimmed, pred_trimmed) else 0
    else:
        return 0

import numpy as np

import numpy as np

def img_pixel_difference(img1, img2):
    """
    Computes the pixel difference between two images after binarization, alignment, and padding.
    Returns the count of different pixels divided by the max surface area (max width * max height).
    """
    # Normalize and binarize images (black text = 1, white background = 0)
    img1, img2 = img1 / 255.0, img2 / 255.0
    img1, img2 = (img1 > 0.5).astype(np.uint8), (img2 > 0.5).astype(np.uint8)
    
    # Get dimensions
    h1, w1 = img1.shape
    h2, w2 = img2.shape
    
    # Determine max dimensions
    max_h, max_w = max(h1, h2), max(w1, w2)
    
    # Compute vertical padding offsets (extra pixels go to the bottom)
    top_pad1 = (max_h - h1) // 2
    bottom_pad1 = max_h - h1 - top_pad1
    top_pad2 = (max_h - h2) // 2
    bottom_pad2 = max_h - h2 - top_pad2
    
    # Create padded images
    padded_img1 = np.zeros((max_h, max_w), dtype=np.uint8)
    padded_img2 = np.zeros((max_h, max_w), dtype=np.uint8)
    
    # Place img1 and img2 at the center left
    padded_img1[top_pad1:h1 + top_pad1, :w1] = img1
    padded_img2[top_pad2:h2 + top_pad2, :w2] = img2
    
    # Compute pixel-wise difference
    diff = np.sum(padded_img1 != padded_img2)
    
    # Compute normalization factor (max surface area)
    max_surface_area = max_h * max_w
    
    return diff, diff / max_surface_area




def img_edit_distance(img1, img2):
    """
    Computes Levenshtein distance between two images based on column-wise comparison.
    """
    img1, img2 = img1 / 255.0, img2 / 255.0  # Normalize images to binary values
    img1, img2 = (img1 <= 0.5).astype(np.uint8), (img2 <= 0.5).astype(np.uint8)

    # Transpose to treat columns as characters
    img1, img2 = img1.T, img2.T

    seq1 = [''.join(map(str, col)) for col in img1]
    seq2 = [''.join(map(str, col)) for col in img2]

    # Pad sequences if lengths differ
    max_height = max(len(seq1), len(seq2))
    seq1 = seq1 + ['0' * len(seq1[0])] * (max_height - len(seq1))
    seq2 = seq2 + ['0' * len(seq2[0])] * (max_height - len(seq2))

    seq1_int = [int(col, 2) for col in seq1]
    seq2_int = [int(col, 2) for col in seq2]

    l_dist = distance.levenshtein(seq1_int, seq2_int)

    return l_dist, float(max(len(seq1_int), len(seq2_int)))

def process_file(gt_file, gt_folder, pred_folder):
        """Process a single file and return its metrics."""

        gt_file_path = os.path.join(gt_folder, gt_file)
        pred_file_path = os.path.join(pred_folder, gt_file)

        # Check if the prediction file exists
        if os.path.exists(pred_file_path):
            gt_image = cv2.imread(gt_file_path)
            pred_image = cv2.imread(pred_file_path)
            if gt_image is None or pred_image is None:
                metrics = {}
            else:
                # Calculate metrics
                metrics = calculate_metrics(gt_image, pred_image)
        else:
            metrics = {}

        return {"file_name": gt_file, "metric_image_missing_from_pred": int(not os.path.exists(pred_file_path)), **metrics}

def generate_metrics_df(gt_folder, pred_folder):
    """
    Generate a dataframe comparing files in the ground truth folder and the prediction folder.
    """
    gt_files = set(os.listdir(gt_folder))

    data_for_df = []

    if USE_MULTITHREADING:
        with ThreadPoolExecutor() as executor:
            results = list(tqdm(executor.map(lambda gt_file: process_file(gt_file, gt_folder, pred_folder), gt_files), total=len(gt_files), desc="Processing files"))
            data_for_df.extend(results)
    else:
        for gt_file in tqdm(gt_files, desc="Processing files"):
            data_for_df.append(process_file(gt_file, gt_folder, pred_folder))

    # Convert to DataFrame
    df = pd.DataFrame(data_for_df)
    return df

if __name__ == "__main__":
    """
    This script matches files between a ground truth (GT) folder and a prediction (Pred) folder,
    calculates metrics for matched files, and checks for missing files.
    Parameters:
    sys.argv[1]: Path to the ground truth folder
    sys.argv[2]: Path to the prediction folder
    sys.argv[3]: Path to the directory where the output dataframe should be saved
    """
    gt_folder = sys.argv[1]
    pred_folder = sys.argv[2]
    output_folder = sys.argv[3]

    # Extract the dataset_name and model_name
    dataset_name = pred_folder.split("/")[-2]
    model_name = pred_folder.split("/")[-3]

    # Generate the metrics dataframe
    df = generate_metrics_df(gt_folder, pred_folder)

    # Save the dataframe
    feature_type = f"metrics-image-{dataset_name}-{model_name}"
    save_csv(df, feature_type, output_folder)
