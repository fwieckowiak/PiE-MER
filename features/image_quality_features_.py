import os
import sys
import tqdm
import cv2
import numpy as np
import pandas as pd
from scipy.stats import entropy, kurtosis
from multiprocessing import Pool
from datasets import load_from_disk
from src.bench_MER_HF.utils import save_csv
# Function to process a single image
def process_image(image):
    img = 255 - image
    _, labels_black = cv2.connectedComponents(img)
    component_sizes_black = np.bincount(labels_black.ravel())
    return component_sizes_black

# Function to compute metrics for a single image
def compute_metrics(index):
    img_name = test_set['img_name'][index]
    image = test_set.select([index])['image'][0]

    if image.mode == "L":
        array_image = np.array(image)
    elif image.mode == "P":
        array_image = np.array(image.convert("RGB"))[:, :, 0]
    else:
        array_image = np.array(image)[:, :, 0]

    # Calculate the image size
    image_size = array_image.size

    bins = process_image(array_image)

    background = bins[0]
    bins_cc = bins[1:]

    values, counts = np.unique(bins_cc, return_counts=True)
    probs = counts / counts.sum()

    # Compute metrics
    entropy_value = entropy(probs)
    cv_value = np.std(counts) / np.mean(counts)
    kurtosis_value = kurtosis(counts)
    peak_to_mean_value = np.max(counts) / np.mean(counts)

    # Calculate features for connected components of size 1
    cc_of_size_1_count = (values == 1).sum()
    cc_of_size_1_normalized = cc_of_size_1_count / image_size

    # Normalize features by image size
    background_normalized = background / image_size
    counts_normalized = counts / image_size

    return {
        "file_name": img_name,
        "image_quality_entropy": entropy_value,
        "image_quality_cv": cv_value,
        "image_quality_kurtosis": kurtosis_value,
        "image_quality_peak_to_mean": peak_to_mean_value,
        "image_quality_background_count": background,
        "image_quality_background_ratio": background_normalized,
        "image_quality_component_sizes": values,
        "image_quality_component_counts": counts,
        "image_quality_component_counts_normalized": counts_normalized.tolist(),  # Convert to list for JSON-like serialization
        "image_quality_cc_of_size_1_count": cc_of_size_1_count,
        "image_quality_cc_of_size_1_normalized": cc_of_size_1_normalized
    }

# Main function to process and save results
def generate_features(dataset_path):
    global test_set
    HF_dataset = load_from_disk(dataset_path)
    test_set = HF_dataset['test']

    num_images = len(test_set)
    results = []

    with Pool(processes=8) as pool:
        for result in tqdm.tqdm(pool.imap_unordered(compute_metrics, range(num_images)), total=num_images):
            results.append(result)

    df = pd.DataFrame(results)

    return df

if __name__ == "__main__":
    dataset_path = sys.argv[1]  # Path to dataset
    path_to_save_dir = sys.argv[2]   # Path to save dir
    df = generate_features(dataset_path)
    feature_type = "image-quality"
    save_csv(df,feature_type,path_to_save_dir)
