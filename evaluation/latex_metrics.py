import sys
import os

# Ajoute le dossier src au PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from Levenshtein import distance as levenshtein_distance  # Efficient Levenshtein library
from nltk.translate.bleu_score import sentence_bleu
import os
import pandas as pd
from bench_MER_HF.utils import save_csv
import sys
from bench_MER_HF.tokenizer_latex import tokenize_latex_equation


# --- Character-Level Metrics ---
def levenshtein_char(gt, pred):
    return levenshtein_distance(gt, pred)

def bleu_char(gt, pred):
    ref = [list(gt)]  # BLEU expects list of lists for references
    hyp = list(pred)
    return sentence_bleu(ref, hyp)

def jaccard_char(gt, pred):
    set_gt = set(gt)
    set_pred = set(pred)
    return len(set_gt & set_pred) / len(set_gt | set_pred) if len(set_gt | set_pred) > 0 else 0

def exact_match_char(gt, pred):
    return 1 if gt == pred else 0

def exact_match_char_ws(gt, pred):
    return 1 if gt.replace(" ", "") == pred.replace(" ", "") else 0

# --- Token-Level Metrics ---
def levenshtein_token(gt_tokens, pred_tokens):
    return levenshtein_distance(gt_tokens, pred_tokens)

def bleu_token(gt_tokens, pred_tokens):
    ref = [gt_tokens]  # BLEU expects list of lists for references
    return sentence_bleu(ref, pred_tokens)

def jaccard_token(gt_tokens, pred_tokens):
    set_gt = set(gt_tokens)
    set_pred = set(pred_tokens)
    return len(set_gt & set_pred) / len(set_gt | set_pred) if len(set_gt | set_pred) > 0 else 0

def exact_match_token(gt_tokens, pred_tokens):
    return 1 if gt_tokens == pred_tokens else 0

def calculate_metrics(gt, pred, gt_tokens, pred_tokens):
    """
    Calculate all metrics based on character-level and token-level inputs.
    """
    gt_len = len(gt) if len(gt) > 0 else 1
    pred_len = len(pred) if len(pred) > 0 else 1
    gt_token_len = len(gt_tokens) if len(gt_tokens) > 0 else 1
    gt_pred_len = len(pred_tokens) if len(pred_tokens) > 0 else 1
    
    len_for_normal = max(gt_len, pred_len)
    len_for_normal_token = max(gt_token_len, gt_pred_len)
    # Character-Level Metrics
    metrics = {
        "metric_latex_levenshtein_char": levenshtein_char(gt, pred),
        "metric_latex_levenshtein_char_normalized": levenshtein_char(gt, pred) / len_for_normal,
        "metric_latex_bleu_char": bleu_char(gt, pred),
        "metric_latex_jaccard_char": jaccard_char(gt, pred),
        "metric_latex_exact_match_char": exact_match_char(gt, pred),
        "metric_latex_exact_match_char_ws": exact_match_char_ws(gt, pred),
    }

    # Token-Level Metric
    metrics.update({
        "metric_latex_levenshtein_token": levenshtein_token(gt_tokens, pred_tokens),
        "metric_latex_levenshtein_token_normalized": levenshtein_token(gt_tokens, pred_tokens) / len_for_normal_token,
        "metric_latex_bleu_token": bleu_token(gt_tokens, pred_tokens),
        "metric_latex_jaccard_token": jaccard_token(gt_tokens, pred_tokens),
        "metric_latex_exact_match_token": exact_match_token(gt_tokens, pred_tokens),
    })
    if levenshtein_token(gt_tokens, pred_tokens) / len_for_normal_token > 1:
        print(gt_tokens)
        print(pred_tokens)
        print(gt)
        print(pred)
        print(gt_len, pred_len)
        print(gt_token_len, gt_pred_len)
        print(len_for_normal, len_for_normal_token)
        print(levenshtein_token(gt_tokens, pred_tokens))
        input("error")

    return metrics
def normalize_for_metrics(text):
    #remove any white space and strip $$
    text = text.replace(" ", "")
    text = text.strip("$$")
    #remove \n as well
    text = text.replace("\n", "")
    return text
    
    
    
def generate_metrics_df(gt_folder, pred_folder):
    """
    Generate a dataframe comparing files in the ground truth folder and the prediction folder.
    """
    gt_files = set(os.listdir(gt_folder))
    pred_files = set(os.listdir(pred_folder))
    
    # Check for missing files in prediction folder
    missing_from_pred = gt_files - pred_files
    
    # Prepare data for the dataframe
    data_for_df = []
    for gt_file in gt_files:
        # Check if the file exists in the prediction folder
        pred_file_exists = gt_file in pred_files
        
        if pred_file_exists:
            # Load the files (adjust loading logic as necessary)
            gt_file_path = os.path.join(gt_folder, gt_file)
            pred_file_path = os.path.join(pred_folder, gt_file)
            
            # Placeholder: Reading content. Replace with the actual file format (e.g., JSON, CSV, etc.)
            with open(gt_file_path, 'r') as gt_f, open(pred_file_path, 'r') as pred_f:
                gt_content = gt_f.read()
                pred_content = pred_f.read()
            
            #normalize pred content :
            pred_content = normalize_for_metrics(pred_content)
            gt_content = normalize_for_metrics(gt_content)

            # Tokenize the equations
            gt_tokens = tokenize_latex_equation(gt_content)
            pred_tokens = tokenize_latex_equation(pred_content)

            # Calculate metrics
            metrics = calculate_metrics(gt_content, pred_content, gt_tokens, pred_tokens)
        else:
            # If the prediction file is missing, metrics will be empty
            metrics = {}
        
        # Add information to the dataframe
        data_for_df.append({
            "file_name": gt_file,
            "metric_latex_missing_from_pred": int(not pred_file_exists),
            **metrics
        })
    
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
    feature_type = f"metrics-latex-{dataset_name}-{model_name}"
    save_csv(df, feature_type, output_folder)
