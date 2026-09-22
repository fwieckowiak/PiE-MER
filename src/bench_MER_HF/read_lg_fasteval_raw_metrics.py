import pandas as pd
import numpy as np
import html



def read_raw_metrics(file_path):
    """
    Reads and parses the RawMetrics CSV log file.
    """
    with open(file_path, 'r') as f:
        lines = f.readlines()
    return lines

def convert_log_to_df(lines):
    """
    Converts lines from the RawMetrics log into a DataFrame.
    """
    new_df = pd.DataFrame()
    for i_line in range(len(lines)):
        if lines[i_line].startswith('*M'):
            # Remove the "*M,"
            lines[i_line] = lines[i_line][3:]
            pred_file, gt_file = lines[i_line].split(',')
            
            pred_file = pred_file.split("/")[-1]
            gt_file = gt_file.split("/")[-1]
            
            stats = lines[i_line + 1].split(",")
            stats_name = stats[::2]  # Every other element starting from index 0
            stats_value = stats[1::2]  # Every other element starting from index 1

            # Append a row to the DataFrame
            row = {"pred_file": [pred_file.strip()], "gt_file": [gt_file.strip()]}
            for i_stat in range(len(stats_name)):
                row[stats_name[i_stat].strip()] = [stats_value[i_stat].strip()]
            new_df = pd.concat([new_df, pd.DataFrame(row)], ignore_index=True)
    return new_df

def convert_columns_to_numeric(df):
    """
    Converts all columns in the DataFrame to numeric where possible and renames numeric columns.
    """
    # Create a dictionary to hold renaming information
    rename_map = {}
    
    for col in df.columns:
        if col != "pred_file" and col != "gt_file":
            rename_map[col] = f"metric_lg_{col}"
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        elif col == "pred_file":
            rename_map[col] = "file_name"
        

        
            

    print(rename_map)
    print(df.columns)
    # Apply the renaming once after the loop
    df.rename(columns=rename_map, inplace=True)
    print(df.columns)
    return df

def read_confusion_matrix(file_path):
    """
    Reads and extracts the confusion matrix from a CSV file.
    """
    with open(file_path, "r") as f:
        lines = f.readlines()

    my_matrix = []
    matrix_started = False
    for line in lines:
        if line == "\n":
            matrix_started = False
        if matrix_started:
            my_matrix.append(line)
        if line.startswith("I."):
            matrix_started = True

    return my_matrix

def process_confusion_matrix(matrix_lines):
    """
    Processes the confusion matrix lines into a NumPy array.
    """
    # Remove header
    header = matrix_lines[0].split(",")[1:]
    header = [h.strip('"') for h in header]

    matrix_lines = matrix_lines[1:]  # Exclude header
    matrix_data = [line.split(",") for line in matrix_lines]

    # Extract the first column and clean the matrix
    first_col = [row[0].strip('"') for row in matrix_data]
    matrix_data = np.array([row[1:-1] for row in matrix_data])  # Remove first and last columns
    matrix_data = np.where(matrix_data == "", 0, matrix_data).astype(int)

    return matrix_data, first_col, header

def find_coords_of_top_n_errors(matrix, n=10):
    """
    Finds the coordinates of the top N errors in the matrix.
    """
    indices = np.argsort(matrix, axis=None)[-n:]
    coords = np.unravel_index(indices, matrix.shape)
    return coords

def print_top_errors(coords, first_col, header, matrix, show_absent=False):
    """
    Prints the top errors with their corresponding header and first column labels.
    """
    print("Top Errors:")
    for i in range(len(coords[0])):
        if not show_absent and ("ABSENT" in (first_col[coords[0][i]], header[coords[1][i]])):
            continue

        rendered_header = html.unescape("&" + header[coords[1][i]]) if header[coords[1][i]].startswith("#") else header[coords[1][i]]
        rendered_first_col = html.unescape("&" + first_col[coords[0][i]]) if first_col[coords[0][i]].startswith("#") else first_col[coords[0][i]]

        print(f"{rendered_header} -> {rendered_first_col} : {matrix[coords[0][i], coords[1][i]]}")



def process_raw_metrics(file_path):
    """
    Reads, parses, and converts the RawMetrics log into a cleaned DataFrame.
    """
    lines = read_raw_metrics(file_path)
    df = convert_log_to_df(lines)
    df = convert_columns_to_numeric(df)
    return df

def process_and_find_errors(matrix_file, top_n=10, show_absent=False):
    """
    Reads and processes a confusion matrix file, then prints the top N errors.
    """
    matrix_lines = read_confusion_matrix(matrix_file)
    matrix_data, first_col, header = process_confusion_matrix(matrix_lines)
    coords = find_coords_of_top_n_errors(matrix_data, n=top_n)
    print_top_errors(coords, first_col, header, matrix_data, show_absent=show_absent)
