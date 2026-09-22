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
from Levenshtein import distance as levenshtein_distance 
from PIL import Image
import os
from scipy.signal import fftconvolve
import matplotlib.pyplot as plt
# Global parameter for enabling/disabling multithreading
USE_MULTITHREADING = False


DEBUG = False


# =====================================================================
# NEW METRICS
# =====================================================================



# ============================================================
# COMMON PREPROCESSING
# ============================================================

def new_binarize(img):
    img = img / 255.0
    return (img < 1).astype(np.uint8)   # black=1, white=0


# ============================================================
# 1) PIXEL DIFFERENCE — TOP-LEFT ALIGN
# ============================================================

def new_img_pixel_diff(img1, img2):
    img1 = new_binarize(img1)
    img2 = new_binarize(img2)

    h1, w1 = img1.shape
    h2, w2 = img2.shape

    H = max(h1, h2)
    W = max(w1, w2)

    pad1 = np.zeros((H, W), dtype=np.uint8)
    pad2 = np.zeros((H, W), dtype=np.uint8)

    pad1[:h1, :w1] = img1
    pad2[:h2, :w2] = img2

    diff = np.sum(pad1 ^ pad2)
    norm = diff / (H * W)

    if DEBUG:
        #display the two images side by side
        
        plt.subplot(1, 3, 1)
        plt.imshow(pad1, cmap="gray")
        plt.title("Image 1")
        plt.subplot(1, 3, 2)
        plt.imshow(pad2, cmap="gray")
        plt.title("Image 2")
        plt.subplot(1, 3, 3)
        plt.imshow(pad1 ^ pad2, cmap="gray")
        plt.title("XOR Difference")
        plt.show()

    return int(diff), float(norm)



def new_img_pixel_diff_histo_corrected_fft(img1, img2, max_shift=20):

    img1 = new_binarize(img1)
    img2 = new_binarize(img2)

    h1, w1 = img1.shape
    h2, w2 = img2.shape

    H = max(h1, h2) + 2 * max_shift
    W = max(w1, w2) + 2 * max_shift

    pad1 = np.zeros((H, W), dtype=np.float32)
    pad2 = np.zeros((H, W), dtype=np.float32)

    pad1[max_shift:max_shift+h1, max_shift:max_shift+w1] = img1
    pad2[max_shift:max_shift+h2, max_shift:max_shift+w2] = img2

    # Cross-correlation
    corr = fftconvolve(pad1, pad2[::-1, ::-1], mode="same")

    # Active pixels per shift
    ones1 = fftconvolve(pad1, np.ones_like(pad2), mode="same")
    ones2 = fftconvolve(pad2, np.ones_like(pad1), mode="same")

    # XOR-equivalent difference
    diff_map = ones1 + ones2 - 2 * corr

    cy, cx = H // 2, W // 2
    valid = diff_map[
        cy - max_shift : cy + max_shift + 1,
        cx - max_shift : cx + max_shift + 1
    ]

    idx = np.unravel_index(np.argmin(valid), valid.shape)
    dy = idx[0] - max_shift
    dx = idx[1] - max_shift

    best_diff = int(np.rint(valid[idx]))
    norm = best_diff / (H * W)

    return best_diff, float(norm), (dy, dx)


# ============================================================
# 3) LEVENSHTEIN ON VERTICAL STRIPS
# ============================================================

def new_img_levenstein(img1, img2):
    img1 = new_binarize(img1)
    img2 = new_binarize(img2)

    h1, w1 = img1.shape
    h2, w2 = img2.shape

    H = max(h1, h2)
    W = max(w1, w2)

    if h1 < H:
        pad = np.zeros((H, w1), dtype=np.uint8)
        pad[:h1] = img1
        img1 = pad

    if h2 < H:
        pad = np.zeros((H, w2), dtype=np.uint8)
        pad[:h2] = img2
        img2 = pad

    if w1 < W:
        pad = np.zeros((H, W), dtype=np.uint8)
        pad[:, :w1] = img1
        img1 = pad
    if w2 < W:
        pad = np.zeros((H, W), dtype=np.uint8)
        pad[:, :w2] = img2
        img2 = pad



    
    if DEBUG:
        #display the two images side by side
        plt.subplot(1, 2, 1)
        plt.imshow(img1, cmap="gray")
        plt.title("Image 1")
        plt.subplot(1, 2, 2)
        plt.imshow(img2, cmap="gray")
        plt.title("Image 2")
        plt.show()


    seq1 = ["".join(str(x) for x in img1[:, i]) for i in range(img1.shape[1])]
    seq2 = ["".join(str(x) for x in img2[:, i]) for i in range(img2.shape[1])]

    l = levenshtein_distance(seq1, seq2)
    norm = l / max(len(seq1), len(seq2))
    return l, norm

def new_exact_match(img1, img2):
    return np.array_equal(img1, img2)



def new_load_image_as_array(path):
    img = Image.open(path).convert("L")  # Convert to grayscale
    return np.array(img)


# =====================================================================
#   END NEW METRICS METRICS
# =====================================================================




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

def calculate_metrics(gt_image,gt_image_path, pred_image,pred_image_path):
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



    new_img_gt = new_load_image_as_array(gt_image_path)
    new_img_pred = new_load_image_as_array(pred_image_path)

    new_pixel_diff, new_pixel_diff_norm = new_img_pixel_diff(new_img_gt, new_img_pred)
    new_pixel_diff_histo, new_pixel_diff_histo_norm, new_best_shift = new_img_pixel_diff_histo_corrected_fft(new_img_gt, new_img_pred)
    new_levenstein_dist, new_levenstein_norm = new_img_levenstein(new_img_gt, new_img_pred)
    new_is_exact_match = new_exact_match(new_img_gt, new_img_pred)





    metrics = {
        "metric_lateximage_exact_match": exact_match,
        "metric_lateximage_exact_match_ignore_whitespace": exact_match_ignore_whitespace,
        "metric_lateximage_levenshtein_distance": lev_dist,
        "metric_lateximage_levenshtein_distance_normalized": lev_dist_normalized,
        "metric_lateximage_levenshtein_max_length": max_len,
        "metric_lateximage_siamese_resnet_cosine_distance": siamese_distance,
        "metric_lateximage_pixel_difference": img_pixel_dif,
        "metric_lateximage_pixel_difference_normalized": img_pixel_dif_normalized,


        "metric_lateximage_new_pixel_difference": new_pixel_diff,
        "metric_lateximage_new_pixel_difference_normalized": new_pixel_diff_norm,

        "metric_lateximage_new_pixel_difference_histo": new_pixel_diff_histo,
        "metric_lateximage_new_pixel_difference_histo_normalized": new_pixel_diff_histo_norm,
        "metric_lateximage_new_pixel_difference_histo_best_shift": new_best_shift,

        "metric_lateximage_new_levenshtein_distance": new_levenstein_dist,
        "metric_lateximage_new_levenshtein_distance_normalized": new_levenstein_norm,

        "metric_lateximage_new_exact_match": new_is_exact_match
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
                metrics = calculate_metrics(gt_image,gt_file_path ,pred_image,pred_file_path)
        else:
            metrics = {}

        return {"file_name": gt_file, "metric_lateximage_missing_from_pred": int(not os.path.exists(pred_file_path)), **metrics}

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
    feature_type = f"metrics-lateximage-{dataset_name}-{model_name}"
    save_csv(df, feature_type, output_folder)
