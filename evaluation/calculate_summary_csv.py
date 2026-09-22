import os
import pandas as pd
import numpy as np

metric_preferences = {
    "metric_latex_exact_match_char": "bigger",
    "metric_latex_bleu_token": "bigger",
    "metric_lg_D_E(%)": "smaller",
    "metric_lg_D_E_symlg": "smaller",
    "metric_latex_edit_score": "bigger",
    "metric_lg_D_B_normalized": "smaller",
    "metric_mml_missing_from_pred": "smaller",
    "metric_latex_missing_from_pred": "smaller",
    "metric_image_missing_from_pred": "smaller",
    "metric_image_exact_match": "bigger",
    "metric_image_exact_match_ignore_whitespace": "bigger",
    "metric_image_levenshtein_distance_normalized": "smaller",
    "metric_image_pixel_difference": "smaller",
    "metric_image_pixel_difference_normalized": "smaller",
    
    # Levenshtein et distances (normalisés)
    "metric_latex_levenshtein_char_normalized": "smaller",
    "metric_latex_levenshtein_token_normalized": "smaller",
    "metric_mml_levenshtein_char_normalized": "smaller",
    "metric_mml_levenshtein_token_normalized": "smaller",
    "metric_mml_tree_edit_distance_normalized": "smaller",

    # Scores de similarité et exact match
    "metric_latex_bleu_char": "bigger",
    "metric_latex_jaccard_char": "bigger",
    "metric_latex_exact_match_char_ws": "bigger",
    "metric_latex_jaccard_token": "bigger",
    "metric_latex_exact_match_token": "bigger",
    "metric_mml_bleu_char": "bigger",
    "metric_mml_jaccard_char": "bigger",
    "metric_mml_exact_match_char": "bigger",
    "metric_mml_bleu_token": "bigger",
    "metric_mml_jaccard_token": "bigger",
    "metric_mml_exact_match_token": "bigger",
    "metric_mml_structural_similarity": "bigger",  # Supposé entre 0 et 1, mais à vérifier

    # Distances cosines (souvent entre 0 et 1, donc ajouté)
    "metric_image_siamese_resnet_cosine_distance": "smaller",
}


def calculate_summary_statistics(df):
    """
    Calculate summary statistics for numeric columns in the DataFrame.

    Parameters:
        df (DataFrame): Input DataFrame.

    Returns:
        DataFrame: Summary statistics.
    """
    summary = pd.DataFrame({
        'n': df.count(),
        'min': df.min(),
        'mean': df.mean(),
        'median': df.median(),
        'max': df.max(),
        'std': df.std()
    })
    try:
        summary['CV (%)'] = (summary['std'] / summary['mean']) * 100
    except:
        summary['CV (%)'] = 0
    return summary[['n', 'min', 'mean', 'median', 'max', 'CV (%)']]


def add_edit_pourcent(df):
    #add as metric the edit distance in %
    #it is 1-metric_latex_levenshtein_char_normalized     
    df['metric_latex_edit_score'] = 1-df['metric_latex_levenshtein_char_normalized']
    return df

def add_delta_Bn(df):
    #delta_Bn is delta B over metric_lg_nNodes²
    df['metric_lg_D_B_normalized'] = df['metric_lg_D_B'] / df['metric_lg_nNodes']**2
    return df

def add_lg_exact_match(df):
    #lg exact match is 1 if dEsymlg=0
    df['metric_lg_exact_match'] = df['metric_lg_D_E_symlg'] == 0
    return df

import numpy as np

def add_delta_Esymlg_percent(df):
    df['metric_lg_D_E_symlg'] = ((df['metric_lg_D_C'] / df['metric_lg_nNodes']) +
                                 np.sqrt(np.where(df['metric_lg_nNodes'] > 1,
                                                  df['metric_lg_D_L'] / (df['metric_lg_nNodes'] * (df['metric_lg_nNodes'] - 1)),
                                                  0))) / 2
    #print the results

    return df

def process_csv_files(directory):
    """
    Process all CSV files in the specified directory and save the summary statistics to new CSV files.

    Parameters:
        directory (str): Path to the directory containing the CSV files.
    """
    for file_name in os.listdir(directory):
        if file_name.startswith("agglo"):

            # Define output file name
            output_file = f"averaged_metrics.csv"
            output_path = os.path.join(directory, output_file)
            
            # Construct full file path
            file_path = os.path.join(directory, file_name)
            
            # Read the CSV file
            df = pd.read_csv(file_path)

            # Filter only numeric columns
            df_only_numbers = df.select_dtypes(include=['float64', 'int64'])
            
            #HERE, they are some empty cells in the df
            #the issue is that it will calculate means excluding the empty cells
            #artificially making the results better than they should be
            #so i will add the worst value possible for each metric
            #look at the metric_preferences dictionary
            #if bigger : set 0 
            #if smaller : set 1
            
            for metric in df_only_numbers.columns:
                print(metric)
                if metric in metric_preferences:
                    if metric_preferences[metric] == "bigger":
                        df_only_numbers[metric] = df_only_numbers[metric].fillna(0)
                    elif metric_preferences[metric] == "smaller":
                        df_only_numbers[metric] = df_only_numbers[metric].fillna(1)
                else:
                    print(f"Metric {metric} not found in metric_preferences dictionary")
            

            #Here, i need to check somethign important in the df:
            #i need to look through the df, and find if they are rows where metric_latex_levenshtein_char_normalized is 0
            #and where metric_image_levenshtein_distance_normalized is > 0

            #if dso, print directory

            # Add 'edit_score' column
            df_only_numbers = add_edit_pourcent(df_only_numbers)
            print(directory)
            df_only_numbers = add_delta_Bn(df_only_numbers)
            df_only_numbers = add_delta_Esymlg_percent(df_only_numbers)
            df_only_numbers = add_lg_exact_match(df_only_numbers)
            #save df_only_number as well
            df_only_numbers.to_csv(os.path.join(directory, "only_numbers.csv"), index=True, index_label="Metric")



            # Calculate summary statistics
            summary = calculate_summary_statistics(df_only_numbers)
            
            # Extract identifier from file name (e.g., 'realFormula' from 'pred_texteller_realFormula_tex.csv')


            # Save the summary statistics to a CSV file
            summary.to_csv(output_path, index=True, index_label="Metric")

            print(f"Processed {file_name} -> Saved summary to {output_file}")

import sys
if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python calculate_summary_csv.py <directory>")
        sys.exit(1)
    directory = sys.argv[1]
    print("Processing CSV files in directory:", directory)
    process_csv_files(directory)

    print("Done processing CSV files in directory:", directory)
