#%%
import sys
import os

# Ajoute le dossier src au PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

import os
import pandas as pd
import sys
from lxml import etree
from difflib import SequenceMatcher
from nltk.translate.bleu_score import sentence_bleu
from Levenshtein import distance as levenshtein_distance
from bench_MER_HF.utils import save_csv

def tokenize_mathml(mathml_string):
    """
    Tokenizes a MathML string into meaningful tokens using lxml.
    """
    try:
        tree = etree.fromstring(mathml_string)
        tokens = []
        for elem in tree.iter():
            tokens.append(elem.tag)
            if elem.text:
                tokens.append(elem.text.strip())
            for key, value in elem.attrib.items():
                tokens.append(f"{key}={value}")
        return tokens
    except Exception as e:
        print(f"Error tokenizing MathML: {e}")
        return []

def bleu_score(reference, hypothesis):
    """
    Calculates BLEU score between two tokenized strings.
    """
    return sentence_bleu([reference], hypothesis)

def levenshtein_distance_token(L_tokens1, L_tokens2):
    max_n_tokens = max(len(L_tokens1), len(L_tokens2))
    if max_n_tokens == 0:
        return 0
    
    return levenshtein_distance(L_tokens1, L_tokens2) / max_n_tokens



def jaccard_similarity(set1, set2):
    """
    Calculates Jaccard similarity between two sets.
    """
    intersection = len(set1 & set2)
    union = len(set1 | set2)
    return intersection / union if union != 0 else 0

def exact_match(string1, string2):
    """
    Checks if two strings are exactly the same.
    """
    return 1 if string1 == string2 else 0

def calculate_tree_edit_distance(gt_tree, pred_tree):
    """
    Calculates Tree Edit Distance (TED) between two MathML trees.
    """
    matcher = SequenceMatcher(None, etree.tostring(gt_tree), etree.tostring(pred_tree))
    return 1 - matcher.ratio()

def structural_similarity(gt_tree, pred_tree):
    """
    Compares the structure of two MathML trees for similarity.
    """
    gt_tags = [elem.tag for elem in gt_tree.iter()]
    pred_tags = [elem.tag for elem in pred_tree.iter()]
    return jaccard_similarity(set(gt_tags), set(pred_tags))

def generate_metrics_df(gt_folder, pred_folder):
    """
    Generates a dataframe comparing files in the ground truth folder and the prediction folder.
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
            gt_file_path = os.path.join(gt_folder, gt_file)
            pred_file_path = os.path.join(pred_folder, gt_file)
            
            with open(gt_file_path, 'r') as gt_f, open(pred_file_path, 'r') as pred_f:
                gt_content = gt_f.read()
                pred_content = pred_f.read()

            # Tokenize the content
            gt_tokens = tokenize_mathml(gt_content)
            pred_tokens = tokenize_mathml(pred_content)

            # Get lengths for normalization
            len_gt_char, len_pred_char = len(gt_content), len(pred_content)
            len_gt_token, len_pred_token = len(gt_tokens), len(pred_tokens)
            max_len_char = max(len_gt_char, len_pred_char)
            max_len_token = max(len_gt_token, len_pred_token)

            # Calculate metrics
            metrics = {
                "metric_mml_levenshtein_char": levenshtein_distance(gt_content, pred_content),
                "metric_mml_levenshtein_char_normalized": levenshtein_distance(gt_content, pred_content) / max_len_char if max_len_char else 0,
                "metric_mml_bleu_char": bleu_score(list(gt_content), list(pred_content)),
                "metric_mml_jaccard_char": jaccard_similarity(set(gt_content), set(pred_content)),
                "metric_mml_exact_match_char": exact_match(gt_content, pred_content),
                "metric_mml_levenshtein_token": levenshtein_distance(gt_tokens,pred_tokens),
                "metric_mml_levenshtein_token_normalized": levenshtein_distance_token(gt_tokens, pred_tokens),
                "metric_mml_bleu_token": bleu_score(gt_tokens, pred_tokens),
                "metric_mml_jaccard_token": jaccard_similarity(set(gt_tokens), set(pred_tokens)),
                "metric_mml_exact_match_token": exact_match(' '.join(gt_tokens), ' '.join(pred_tokens)),
            }

            # Parse trees for structural metrics
            # try:
            #     gt_tree = etree.fromstring(gt_content)
            #     pred_tree = etree.fromstring(pred_content)
            #     max_tree_length = max(len(etree.tostring(gt_tree)), len(etree.tostring(pred_tree)))

            #     tree_edit_distance = calculate_tree_edit_distance(gt_tree, pred_tree)

            #     metrics["metric_mml_tree_edit_distance"] = tree_edit_distance
            #     metrics["metric_mml_tree_edit_distance_normalized"] = tree_edit_distance / max_tree_length if max_tree_length else 0
            #     metrics["metric_mml_structural_similarity"] = structural_similarity(gt_tree, pred_tree)
            # except Exception as e:
            #     print(f"Error parsing trees: {e}")
        #     #save dummy metrics
            metrics["metric_mml_tree_edit_distance"] = -1
            metrics["metric_mml_tree_edit_distance_normalized"] = 1
            metrics["metric_mml_structural_similarity"] = 0
                
        else:
            # If the prediction file is missing, metrics will be empty
            metrics = {}

        # Add information to the dataframe
        data_for_df.append({
            "file_name": gt_file,
            "metric_mml_missing_from_pred": int(not pred_file_exists),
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

    # Extract dataset name and model name
    dataset_name = pred_folder.split("/")[-2]
    model_name = pred_folder.split("/")[-3]

    # Generate the metrics dataframe
    df = generate_metrics_df(gt_folder, pred_folder)

    # Save the dataframe
    feature_type = f"metrics-mml-{dataset_name}-{model_name}"
    save_csv(df, feature_type, output_folder)
