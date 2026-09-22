#%%
import sys
import os
import gc
from Levenshtein import distance as levenshtein_distance 
import pandas as pd
import numpy as np
import cv2
from concurrent.futures import ProcessPoolExecutor
from tqdm import tqdm

# Assure que le dossier src est accessible
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
from bench_MER_HF.utils import save_csv


from PIL import Image
import os
from scipy.signal import fftconvolve
import matplotlib.pyplot as plt
DEBUG = False 

# =====================================================================
# CONFIGURATION
# =====================================================================
USE_MULTIPROCESSING = True
MAX_WORKERS = 8
BATCH_SIZE = 1000

# =====================================================================
# PREPROCESSING
# =====================================================================
def preprocess_image_general(image):
    """Convertit l'image en niveaux de gris et normalise."""
    if len(image.shape) == 3:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    return image

# =====================================================================
# METRIQUES
# =====================================================================
def my_exact_match(gt_array, pred_array):
    if gt_array.shape != pred_array.shape:
        return 0
    return 1 if np.array_equal(gt_array, pred_array) else 0

def exact_match_without_vertical_whitespace(gt_array, pred_array):
    def remove_whitespace(img):
        non_empty_columns = np.any(img < 255, axis=0)
        return img[:, non_empty_columns]

    gt_trimmed = remove_whitespace(gt_array)
    pred_trimmed = remove_whitespace(pred_array)

    if gt_trimmed.shape == pred_trimmed.shape:
        return 1 if np.array_equal(gt_trimmed, pred_trimmed) else 0
    return 0

def img_pixel_difference(img1, img2):
    img1, img2 = img1 / 255.0, img2 / 255.0
    img1, img2 = (img1 > 0.5).astype(np.uint8), (img2 > 0.5).astype(np.uint8)
    
    h1, w1 = img1.shape
    h2, w2 = img2.shape
    max_h, max_w = max(h1, h2), max(w1, w2)
    
    top_pad1 = (max_h - h1) // 2
    bottom_pad1 = max_h - h1 - top_pad1
    top_pad2 = (max_h - h2) // 2
    bottom_pad2 = max_h - h2 - top_pad2
    
    padded_img1 = np.zeros((max_h, max_w), dtype=np.uint8)
    padded_img2 = np.zeros((max_h, max_w), dtype=np.uint8)
    
    padded_img1[top_pad1:h1 + top_pad1, :w1] = img1
    padded_img2[top_pad2:h2 + top_pad2, :w2] = img2
    
    diff = np.sum(padded_img1 != padded_img2)
    max_surface_area = max_h * max_w
    return diff, diff / max_surface_area

def img_edit_distance(img1, img2):
    img1, img2 = img1 / 255.0, img2 / 255.0
    img1, img2 = (img1 <= 0.5).astype(np.uint8), (img2 <= 0.5).astype(np.uint8)

    img1, img2 = img1.T, img2.T
    seq1 = [''.join(map(str, col)) for col in img1]
    seq2 = [''.join(map(str, col)) for col in img2]

    seq1_int = [int(col, 2) for col in seq1]
    seq2_int = [int(col, 2) for col in seq2]

    l_dist = levenshtein_distance(seq1_int, seq2_int)
    return l_dist, float(max(len(seq1_int), len(seq2_int)))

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

def calculate_metrics(gt_image,gt_image_path, pred_image,pred_image_path):
    gt_array = preprocess_image_general(gt_image)
    pred_array = preprocess_image_general(pred_image)

    exact_match = my_exact_match(gt_array, pred_array)
    exact_match_ignore_ws = exact_match_without_vertical_whitespace(gt_array, pred_array)
    lev_dist, max_len = img_edit_distance(gt_array, pred_array)
    lev_norm = lev_dist / max_len if max_len > 0 else 0
    pix_diff, pix_norm = img_pixel_difference(gt_array, pred_array)

    new_img_gt = new_load_image_as_array(gt_image_path)
    new_img_pred = new_load_image_as_array(pred_image_path)

    new_pixel_diff, new_pixel_diff_norm = new_img_pixel_diff(new_img_gt, new_img_pred)
    new_pixel_diff_histo, new_pixel_diff_histo_norm, new_best_shift = new_img_pixel_diff_histo_corrected_fft(new_img_gt, new_img_pred)
    new_levenstein_dist, new_levenstein_norm = new_img_levenstein(new_img_gt, new_img_pred)
    new_is_exact_match = new_exact_match(new_img_gt, new_img_pred)




    return {
        "metric_mmlimage_exact_match": exact_match,
        "metric_mmlimage_exact_match_ignore_whitespace": exact_match_ignore_ws,
        "metric_mmlimage_levenshtein_distance": lev_dist,
        "metric_mmlimage_levenshtein_distance_normalized": lev_norm,
        "metric_mmlimage_levenshtein_max_length": max_len,
        "metric_mmlimage_pixel_difference": pix_diff,
        "metric_mmlimage_pixel_difference_normalized": pix_norm,


        "metric_mmlimage_new_pixel_difference": new_pixel_diff,
        "metric_mmlimage_new_pixel_difference_normalized": new_pixel_diff_norm,

        "metric_mmlimage_new_pixel_difference_histo": new_pixel_diff_histo,
        "metric_mmlimage_new_pixel_difference_histo_normalized": new_pixel_diff_histo_norm,
        "metric_mmlimage_new_pixel_difference_histo_best_shift": new_best_shift,

        "metric_mmlimage_new_levenshtein_distance": new_levenstein_dist,
        "metric_mmlimage_new_levenshtein_distance_normalized": new_levenstein_norm,

        "metric_mmlimage_new_exact_match": new_is_exact_match
    }

# =====================================================================
# TRAITEMENT DE FICHIER UNIQUE
# =====================================================================
def process_file(gt_file, gt_folder, pred_folder):
    gt_file_path = os.path.join(gt_folder, gt_file)
    pred_file_path = os.path.join(pred_folder, gt_file)

    if not os.path.exists(pred_file_path):
        return {"file_name": gt_file, "metric_mmlimage_missing_from_pred": 1}

    gt_image = cv2.imread(gt_file_path, cv2.IMREAD_GRAYSCALE)
    pred_image = cv2.imread(pred_file_path, cv2.IMREAD_GRAYSCALE)

    if gt_image is None or pred_image is None:
        return {"file_name": gt_file, "metric_mmlimage_missing_from_pred": 1}

    metrics = calculate_metrics(gt_image,gt_file_path, pred_image,pred_file_path)
    return {"file_name": gt_file, "metric_mmlimage_missing_from_pred": 0, **metrics}

# Wrapper picklable pour multiprocessing
def process_wrapper(args):
    gt_file, gt_folder, pred_folder = args
    return process_file(gt_file, gt_folder, pred_folder)

# =====================================================================
# GENERATION DU DATAFRAME GLOBAL
# =====================================================================
def generate_metrics_df(gt_folder, pred_folder, output_tmp="partial_metrics.csv"):
    gt_files = list(os.listdir(gt_folder))
    data_for_df = []

    if os.path.exists(output_tmp):
        os.remove(output_tmp)

    if USE_MULTIPROCESSING:
        args = [(f, gt_folder, pred_folder) for f in gt_files]
        with ProcessPoolExecutor(max_workers=MAX_WORKERS) as executor:
            for i, res in enumerate(tqdm(executor.map(process_wrapper, args),
                                         total=len(gt_files),
                                         desc="Processing images",
                                         dynamic_ncols=True, mininterval=1)):
                data_for_df.append(res)
                if (i + 1) % BATCH_SIZE == 0:
                    pd.DataFrame(data_for_df).to_csv(output_tmp, mode="a",
                                                     header=not os.path.exists(output_tmp),
                                                     index=False)
                    data_for_df.clear()
                    gc.collect()
    else:
        for i, gt_file in enumerate(tqdm(gt_files, desc="Processing images", dynamic_ncols=True)):
            data_for_df.append(process_file(gt_file, gt_folder, pred_folder))
            if (i + 1) % BATCH_SIZE == 0:
                pd.DataFrame(data_for_df).to_csv(output_tmp, mode="a",
                                                 header=not os.path.exists(output_tmp),
                                                 index=False)
                data_for_df.clear()
                gc.collect()

    # Sauvegarde finale
    if data_for_df:
        pd.DataFrame(data_for_df).to_csv(output_tmp, mode="a",
                                         header=not os.path.exists(output_tmp),
                                         index=False)

    df = pd.read_csv(output_tmp)
    return df

# =====================================================================
# MAIN
# =====================================================================
if __name__ == "__main__":
    gt_folder = sys.argv[1]
    pred_folder = sys.argv[2]
    output_folder = sys.argv[3]

    dataset_name = pred_folder.split("/")[-2]
    model_name = pred_folder.split("/")[-3]

    df = generate_metrics_df(gt_folder, pred_folder)

    feature_type = f"metrics-mmlimage-{dataset_name}-{model_name}"
    save_csv(df, feature_type, output_folder)
