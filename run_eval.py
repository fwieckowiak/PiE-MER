"""Run the full benchmark pipeline for one or more models and datasets.

This script is the top-level evaluator for the project. It groups datasets by
input source, then delegates to run_benchmark.py so the existing conversion,
prediction, metric, and summary steps still run in the standard order.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def load_registry(project_root: Path) -> tuple[list[str], list[str], dict[str, int]]:
    registry_path = project_root / "configs" / "project_registry.json"
    with registry_path.open("r", encoding="utf-8") as handle:
        registry = json.load(handle)

    datasets = [entry["name"] if isinstance(entry, dict) else entry for entry in registry.get("datasets", [])]
    models = [entry["name"] if isinstance(entry, dict) else entry for entry in registry.get("models", [])]

    dpi_info: dict[str, int] = {}
    for entry in registry.get("datasets", []):
        if isinstance(entry, dict):
            dpi_info[f"{entry['name']}_Dataset_HF"] = int(entry.get("dpi", 300))
    for entry in registry.get("models", []):
        if isinstance(entry, dict):
            dpi_info[entry["name"]] = int(entry.get("dpi", 300))

    return models, datasets, dpi_info


def load_available_targets(project_root: Path) -> tuple[list[str], list[str]]:
    models, datasets, _ = load_registry(project_root)
    return models, datasets


def infer_source(dataset: str) -> str:
    if dataset.startswith(("Lumi", "EPO", "Verif")):
        return "mml"
    return "latex"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the full PiE-MER benchmark pipeline."
    )
    parser.add_argument(
        "--project-root",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Repository root containing the project registry and docs/ scripts.",
    )
    parser.add_argument(
        "--models",
        nargs="+",
        default=None,
        help="Models to evaluate. Defaults to the models listed in configs/project_registry.json.",
    )
    parser.add_argument(
        "--datasets",
        nargs="+",
        default=None,
        help="Datasets to evaluate. Defaults to the datasets listed in configs/project_registry.json.",
    )
    parser.add_argument(
        "--source",
        choices=("auto", "latex", "mml"),
        default="auto",
        help="Input source passed to run_benchmark.py. Use auto to split datasets by type.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the commands without running them.",
    )
    return parser.parse_args()


def validate_items(label: str, values: list[str], allowed: list[str]) -> None:
    if not allowed:
        return

    missing = [value for value in values if value not in allowed]
    if missing:
        allowed_preview = ", ".join(allowed)
        raise ValueError(
            f"Unknown {label}: {', '.join(missing)}. Available {label}: {allowed_preview}"
        )


def run_benchmark(project_root: Path, models: list[str], datasets: list[str], source: str, dry_run: bool) -> None:
    if not models or not datasets:
        return

    command = [
        sys.executable,
        str(project_root / "run_benchmark.py"),
        "--models",
        *models,
        "--datasets",
        *datasets,
        "--source",
        source,
    ]
    print(" ".join(command))
    if not dry_run:
        subprocess.run(command, cwd=project_root, check=True)


def main() -> int:
    args = parse_args()
    project_root = args.project_root

    default_models, default_datasets = load_available_targets(project_root)
    models = args.models or default_models
    datasets = args.datasets or default_datasets

    if not models:
        raise ValueError("No models were provided and no defaults were found.")
    if not datasets:
        raise ValueError("No datasets were provided and no defaults were found.")

    validate_items("models", models, default_models)
    validate_items("datasets", datasets, default_datasets)

    if not models or not datasets:
        return 0

    if args.source == "auto":
        grouped_datasets: dict[str, list[str]] = {"latex": [], "mml": []}
        for dataset in datasets:
            grouped_datasets[infer_source(dataset)].append(dataset)

        for source, grouped in grouped_datasets.items():
            run_benchmark(project_root, models, grouped, source, args.dry_run)
    else:
        run_benchmark(project_root, models, datasets, args.source, args.dry_run)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
