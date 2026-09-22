#%%
# Usage:
# python3 run_benchmark.py --models all --datasets Lumitestv0 Lumitestv1

import os
import argparse
from itertools import product
import json 


def load_registry(project_root):
    registry_path = os.path.join(project_root, "configs", "project_registry.json")
    with open(registry_path, "r", encoding="utf-8") as f:
        registry = json.load(f)

    datasets = [entry["name"] if isinstance(entry, dict) else entry for entry in registry.get("datasets", [])]
    models = [entry["name"] if isinstance(entry, dict) else entry for entry in registry.get("models", [])]
    return models, datasets


# Parse arguments
parser = argparse.ArgumentParser(description="Run full benchmark pipeline")
parser.add_argument("--models", type=str, nargs='+', required=True, help="List of models")
parser.add_argument("--datasets", type=str, nargs='+', required=True, help="List of datasets")
parser.add_argument("--source", type=str, required=True, help="Source type")
args = parser.parse_args()
print(args.models)
models = args.models
datasets = args.datasets
source_type = args.source

if source_type != "latex" and source_type != "mml":
    raise ValueError("Source type must be either 'latex' or 'mml'")

# Get project root
path_to_project = os.path.dirname(os.path.abspath(__file__))

# Read the canonical registry
all_models, all_datasets = load_registry(path_to_project)

if models == ["all"]:
    models = all_models
else:
    for model in models:
        if model not in all_models and model != "mistralocr":
            raise ValueError(f"Model '{model}' not found in list of available models")

if datasets == ["all"]:
    datasets = all_datasets
else:
    for dataset in datasets:
        if dataset not in all_datasets:
            raise ValueError(f"Dataset '{dataset}' not found in list of available datasets")

print(models)
print(datasets)

# Loop through all combinations
for model, dataset in product(models, datasets):
    print(f"\n Running pipeline for model='{model}', dataset='{dataset}'")

    os.system(f"docs/add_dataset.sh {path_to_project} {dataset} --source {source_type}")

    os.system(f"docs/run_preds.sh {path_to_project} {dataset} {model} --source {source_type}")

    os.system(f"docs/compute_metrics.sh {path_to_project} {dataset} {model} --source {source_type}")

    os.system(f"docs/generate_table_summary.sh {path_to_project} {dataset} {model}")


    os.system(f"python3 global_eval/individual_result_summary.py {model} {dataset}")
# %%
