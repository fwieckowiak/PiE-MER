import os
import sys
import pandas as pd
import shutil
from datasets import load_from_disk

# Safety measure: Confirm before deleting directories
def safe_remove_dir(path):
    """Remove a directory safely with user confirmation."""
    if os.path.exists(path):
        confirm = input(f"Are you sure you want to delete the folder '{path}'? (yes/no): ")
        if confirm.lower() == "yes":
            shutil.rmtree(path, ignore_errors=True)
            print(f"Deleted folder: {path}")
        else:
            print(f"Skipped deletion of folder: {path}")

# Load dataset from a given path
def load_dataset(dataset_path):
    """Load a Hugging Face dataset from a specified path."""
    if not os.path.exists(dataset_path):
        raise FileNotFoundError(f"Dataset path '{dataset_path}' does not exist.")
    return load_from_disk(dataset_path)

# Print dataset report
def print_report(dataset):
    """Print a report for each split in the dataset."""
    for split in dataset.keys():
        print(f"Split: {split}")
        print(f"Number of rows: {len(dataset[split])}")
        print("\n")
    print(f"Features: {list(dataset[split].features)}")

# Save data to specified folder
def save_data(format_type, name, content, folder):
    """Save content in a specified format to the given folder."""
    os.makedirs(folder, exist_ok=True)
    name = os.path.splitext(name)[0]  # Remove file extensions if present
    filepath = os.path.join(folder, f"{name}{format_type}")

    #content can be either :
    # "$$ text $$"
    # "$ text $"
    # \begin{equation*} text \end{equation*}
    # \begin{align*} text \end{align*}
    
    #if it is equation*, $$ or $, convert it to :
    # "$$ text $$"
    
    #else keep the align
    
    if content.startswith("\\begin{equation*}"):
        content = content.replace("\\begin{equation*}", "$$").replace("\\end{equation*}", "$$")
    elif content.startswith("\\begin{align*}"):
        pass
    elif content.startswith("$ "):
        content = "$$ " +content.strip("$") + " $$"
    elif content.startswith("$$"):
        pass
    else:
        content = "$$ " + content + " $$"
    
    with open(filepath, 'w') as f:
        if format_type == ".txt":
            f.write(f"{content}")  # Add delimiters for LaTeX
        else:
            f.write(content)

# Main processing function
def process_dataset(dataset_path, output_folder, img_field, content_field, format_type):
    """
    Process a dataset and save the content to the specified folder.
    
    Args:
        dataset_path (str): Path to the dataset.
        output_folder (str): Path to save the output files.
        img_field (str): Name of the image field in the dataset.
        content_field (str): Name of the content field (e.g., LaTeX, MML).
        format_type (str): File extension to save content (.txt, .mml, etc.).
    """
    # Load dataset
    #create output folder
    safe_remove_dir(output_folder)
    os.makedirs(output_folder, exist_ok=True)
    
    dataset = load_dataset(dataset_path)
    print("Loaded dataset:")
    print_report(dataset)

    # Prepare DataFrame for processing
    for split in ["test"]:#dataset.keys():
        df = pd.DataFrame({
            'img_name': dataset[split][img_field],
            'content': dataset[split][content_field]
        })

        # Save each row to the specified output folder
        for _, row in df.iterrows():
            save_data(format_type, row['img_name'], row['content'], output_folder)

# Command-line entry point
if __name__ == "__main__":
    """usage : python convert_HF_to_GT_tex.py <dataset_path> <output_folder> <img_field> <content_field> <format_type>
    """
    # Parse command-line arguments with defaults
    dataset_path = sys.argv[1] if len(sys.argv) > 1 else "/path/to/default_dataset"
    output_folder = sys.argv[2] if len(sys.argv) > 2 else "/path/to/default_output"
    img_field = sys.argv[3] if len(sys.argv) > 3 else "img_name"    # Default field for images
    content_field = sys.argv[4] if len(sys.argv) > 4 else "latex_tokenized"   # Default content field
    format_type = sys.argv[5] if len(sys.argv) > 5 else ".txt"       # Default format

    # if the output folder exists, skip
    if os.path.exists(output_folder):
        print(f"Output folder '{output_folder}' already exists. Skipping processing.")
        sys.exit(0)
    # Process the dataset
    process_dataset(dataset_path, output_folder, img_field, content_field, format_type)