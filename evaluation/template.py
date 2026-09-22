#%%
from bench_MER_HF.utils import save_csv
import pandas as pd
import os
import sys

def calculate_metrics(gt_file, pred_file):
    """
    Calculate metrics between a ground truth file and a prediction file.
    This is a placeholder function, replace it with actual metric calculations.
    """
    # Placeholder: Example metric (length similarity)
    return {"metric_1": len(gt_file) - len(pred_file)}

def generate_metrics_df(gt_folder, pred_folder):
    """
    Generates a dataframe comparing files in the ground truth folder and the prediction folder.
    Calculates metrics for each matched file and checks for missing files.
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
            
            # Calculate metrics
            metrics = calculate_metrics(gt_content, pred_content)
        else:
            # If the prediction file is missing, metrics will be empty
            metrics = {}
        
        # Add information to the dataframe
        data_for_df.append({
            "file_name": gt_file,
            "missing_from_pred": not pred_file_exists,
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

    
    #extract the dataset_name and model_name
    dataset_name = pred_folder.split("/")[-2]
    model_name = pred_folder.split("/")[-3]
    
    # Generate the metrics dataframe
    df = generate_metrics_df(gt_folder, pred_folder)
    
    # Save the dataframe
    feature_type = f"metrics-template-{dataset_name}-{model_name}"
    save_csv(df, feature_type, output_folder)

#%%


