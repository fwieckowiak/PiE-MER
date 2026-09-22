import os
import re
import argparse
import pandas as pd
from datasets import load_dataset, DatasetDict
from datasets.utils.logging import set_verbosity_debug
import json
from pathlib import Path

DUMMY_IMAGE_NAME = "dummy_image.png"
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
HF_DATA_DIR = PROJECT_ROOT / "data" / "HF"


def resolve_vocab_path() -> Path:
    candidates = [
        PROJECT_ROOT / "latex_vocab.txt",
        PROJECT_ROOT / "src" / "bench_MER_HF" / "latex_vocab.txt",
        SCRIPT_DIR / "../src/bench_MER_HF/latex_vocab.txt",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    raise FileNotFoundError(
        "Unable to find latex_vocab.txt. Expected one of: "
        + ", ".join(str(path) for path in candidates)
    )


VOCAB_PATH = resolve_vocab_path()

def load_latex_vocab(vocab_path):
    with open(vocab_path, encoding="latin-1", newline="\n") as f:
        vocab_lines = [line.strip() for line in f.readlines()]
    latex_vocab = sorted(vocab_lines, key=len, reverse=True)
    escaped_commands = [re.escape(cmd) for cmd in latex_vocab]
    command_pattern = "|".join(escaped_commands)
    return re.compile(f"({command_pattern})")

def tokenize_latex_equation(equation, command_regex):
    tokenized = command_regex.sub(r' \1 ', equation)
    tokenized = re.sub(r'\s+', ' ', tokenized).strip()
    return tokenized

def create_dataset(image_folder, csv_path):
    # Compute output path based on image folder name
    original_folder_name = os.path.basename(os.path.normpath(image_folder))
    output_path = os.path.join(HF_DATA_DIR, f"{original_folder_name}_Dataset_HF")
    os.makedirs(HF_DATA_DIR, exist_ok=True)

    # Load DataFrame and vocab
    df = pd.read_csv(csv_path)
    # Prepare DataFrame
    df["file_name"] = df["img_name"]



    if "latex" in df.columns:
        df = df.dropna(subset=["latex"])
        command_regex = load_latex_vocab(VOCAB_PATH)

        df["latex_tokenized"] = df["latex"].apply(lambda x: tokenize_latex_equation(x, command_regex))
        df["len_latex"] = df["latex"].apply(len)
        df["len_token"] = df["latex_tokenized"].apply(lambda x: len(x.split(" ")))

    df["split"] = "test"

    # Add dummy row
    dummy_row = df.iloc[0].copy()
    dummy_path = os.path.join(image_folder, DUMMY_IMAGE_NAME)
    if not os.path.exists(dummy_path):
        src_path = os.path.join(image_folder, dummy_row["file_name"])
        os.system(f"cp '{src_path}' '{dummy_path}'")
    dummy_row["file_name"] = DUMMY_IMAGE_NAME
    dummy_row["split"] = "train"
    df = pd.concat([df, pd.DataFrame([dummy_row])], ignore_index=True)

    # Save metadata
    metadata_path = os.path.join(image_folder, "metadata.csv")
    df.to_csv(metadata_path, index=False)

    # Load dataset and split
    set_verbosity_debug()
    dataset = load_dataset("imagefolder", data_dir=image_folder, split="train")
    test_dataset = dataset.filter(lambda x: x["split"] == "test")
    train_dataset = dataset.filter(lambda x: x["split"] == "train")
    dataset_dict = DatasetDict({"test": test_dataset, "train": train_dataset})

    # Save HF dataset
    if os.path.exists(output_path):
        os.system(f"rm -rf '{output_path}'")
    dataset_dict.save_to_disk(output_path)
    print(f"Dataset saved to: {output_path}")


def write_registry(dataset_name, dpi):
    project_root = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
    registry_path = os.path.join(project_root, "configs", "project_registry.json")

    with open(registry_path, "r", encoding="utf-8") as f:
        registry = json.load(f)

    datasets = registry.setdefault("datasets", [])
    if not any(isinstance(item, dict) and item.get("name") == dataset_name for item in datasets):
        datasets.append({"name": dataset_name, "dpi": dpi})
    else:
        for item in datasets:
            if isinstance(item, dict) and item.get("name") == dataset_name:
                item["dpi"] = dpi

    with open(registry_path, "w", encoding="utf-8") as f:
        json.dump(registry, f, indent=2)


def add_dataset_to_list(image_folder,dpi):
    dataset_name = image_folder.split("/")[-1]
    write_registry(dataset_name, dpi)
    print(f"Added {dataset_name} to the canonical project registry.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert images and CSV into a HuggingFace imagefolder dataset.")
    parser.add_argument("--image_folder", type=str, required=True, help="Path to folder with images")
    parser.add_argument("--csv_path", type=str, required=True, help="Path to metadata CSV")
    parser.add_argument("--dpi", type=int, default=300, help="DPI of the images")
    args = parser.parse_args()
    create_dataset(args.image_folder, args.csv_path)
    add_dataset_to_list(args.image_folder,args.dpi)