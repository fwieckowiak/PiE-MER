import argparse
import os
from itertools import product
from pathlib import Path

import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PRED_ROOT = PROJECT_ROOT / "data" / "pred"
DEFAULT_OUTPUT_PATH = PROJECT_ROOT / "global_eval" / "heatmaps.png"


def discover_models(pred_root: Path) -> list[str]:
    if not pred_root.exists():
        return []

    return [model for model in os.listdir(pred_root) if "_leg" not in model]


def discover_datasets(pred_root: Path, models: list[str]) -> list[str]:
    datasets = []
    for model in models:
        model_path = pred_root / model
        if not model_path.is_dir():
            continue
        for dataset in os.listdir(model_path):
            if dataset not in datasets:
                datasets.append(dataset)
    return [dataset for dataset in datasets if dataset != "PiEMER_sample"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate summary heatmaps from evaluated predictions.")
    parser.add_argument(
        "--pred-root",
        type=Path,
        default=DEFAULT_PRED_ROOT,
        help="Root directory that contains model subfolders under data/pred.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_PATH,
        help="Path where the heatmap figure should be written.",
    )
    parser.add_argument(
        "--models",
        nargs="+",
        default=None,
        help="Optional model list. Defaults to the models found under --pred-root.",
    )
    parser.add_argument(
        "--datasets",
        nargs="+",
        default=None,
        help="Optional dataset list. Defaults to the datasets found under --pred-root.",
    )
    parser.add_argument(
        "--metrics",
        nargs="+",
        default=None,
        help="Optional metric list. Defaults to the built-in heatmap metric selection.",
    )
    return parser.parse_args()


# Metrics for exact match and Levenshtein
exact_match_metrics = [
    "metric_image_exact_match",
    "metric_latex_exact_match_token",
    "metric_mml_exact_match_token",
    "metric_lg_exact_match",
]

levenshtein_metrics = [
    "metric_image_levenshtein_distance_normalized",
    "metric_latex_levenshtein_token_normalized",
    "metric_mml_levenshtein_token_normalized",
    "metric_lg_D_E_symlg",
]

# Metric display name mapping
metric_name_map = {
    "metric_image_levenshtein_distance_normalized": "Image Levenshtein Score",
    "metric_latex_levenshtein_token_normalized": "LaTeX Levenshtein Score",
    "metric_mml_levenshtein_token_normalized": "MathML Levenshtein Score",
    "metric_lg_D_E_symlg": "LabelGraph Δ E_symlg Score",
    "metric_image_exact_match": "Image Exact Match",
    "metric_latex_exact_match_token": "LaTeX Exact Match",
    "metric_mml_exact_match_token": "MathML Exact Match",
    "metric_lg_exact_match": "LabelGraph Exact Match",
    "metric_mml_bleu_token": "MathML BLEU",
    "metric_mmlimage_exact_match": "Visual Exact Match",
    "metric_cleanedmml_exact_match_token": "MathML Exact Match",
}

# Define metric direction for colormap scaling
metric_direction = {
    "metric_latex_exact_match_char": "bigger",
    "metric_latex_bleu_token": "bigger",
    "metric_lg_D_E(%)": "smaller",
    "metric_lg_D_E_symlg": "smaller",
    "metric_lg_exact_match": "bigger",
    "metric_latex_edit_score": "bigger",
    "metric_lg_D_B_normalized": "smaller",
    "metric_cleanedmml_missing_from_pred": "smaller",
    "metric_latex_missing_from_pred": "smaller",
    "metric_lateximage_missing_from_pred": "smaller",
    "metric_lateximage_exact_match": "bigger",
    "metric_lateximage_exact_match_ignore_whitespace": "bigger",
    "metric_lateximage_levenshtein_distance_normalized": "smaller",
    "metric_mmlimage_missing_from_pred": "smaller",
    "metric_mmlimage_exact_match": "bigger",
    "metric_mmlimage_exact_match_ignore_whitespace": "bigger",
    "metric_mmlimage_levenshtein_distance_normalized": "smaller",
    "metric_latex_levenshtein_char_normalized": "smaller",
    "metric_latex_levenshtein_token_normalized": "smaller",
    "metric_mml_levenshtein_char_normalized": "smaller",
    "metric_mml_levenshtein_token_normalized": "smaller",
    "metric_mml_tree_edit_distance_normalized": "smaller",
    "metric_cleanedmml_levenshtein_char_normalized": "smaller",
    "metric_cleanedmml_levenshtein_token_normalized": "smaller",
    "metric_cleanedmml_tree_edit_distance_normalized": "smaller",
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
    "metric_mml_structural_similarity": "bigger",
    "metric_cleanedmml_bleu_char": "bigger",
    "metric_cleanedmml_jaccard_char": "bigger",
    "metric_cleanedmml_exact_match_char": "bigger",
    "metric_cleanedmml_bleu_token": "bigger",
    "metric_cleanedmml_jaccard_token": "bigger",
    "metric_cleanedmml_exact_match_token": "bigger",
    "metric_cleanedmml_structural_similarity": "bigger",
    "metric_image_siamese_resnet_cosine_distance": "smaller",
}
# Add new metrics to metric_name_map
metric_name_map.update({
    "metric_mmlimage_new_pixel_difference_histo_normalized": "mmlimage_new_pixel_diff",
    "metric_mmlimage_new_levenshtein_distance_normalized": "mmlimage_new_levenshtein",
})

# Add new metrics to metric_direction
metric_direction.update({
    "metric_mmlimage_new_pixel_difference_histo_normalized": "smaller",
    "metric_mmlimage_new_levenshtein_distance_normalized": "smaller",
})
models = ['pix2tex','Qwen', 'YourOCR', 'dotsOCR', 'mathnetR', 'texteller', 'gpt4mini', 'MathMLOCRv0', 'MathMLOCRv1', 'MathMLOCRv1BIN']

def create_red_to_green_cmaps():
    colors = [(0.8, 0.3, 0.2), (0.9, 0.9, 0.3), (0.2, 0.8, 0.3)]
    cmap = mcolors.LinearSegmentedColormap.from_list("red_to_green", colors, N=100)
    return cmap, cmap.reversed()

red_to_green_cmap, reversed_red_to_green_cmap = create_red_to_green_cmaps()

def load_metrics_data(models, datasets, metric_keys):
    data = {metric: [] for metric in metric_keys}
    L_no_data = []
    for dataset, model in product(datasets, models):
        path = f"../data/pred/{model}/{dataset}/summary/averaged_metrics.csv"
        if os.path.exists(path):
            df = pd.read_csv(path)
            for metric in metric_keys:
                try:
                    value = df.loc[df['Metric'] == metric, 'mean'].values[0]
                except IndexError:
                    value = 0 if metric_direction.get(metric, "bigger") == "bigger" else 1
                    print(f"Metric not found: {metric}")
                data[metric].append((dataset, model, value))
        else:
            print(f"File not found: {path}")
            L_no_data.append((model, dataset))

    print(f"Loaded metrics data for {len(models)} models and {len(datasets)} datasets.")

    return data, L_no_data

model_rename_map = {
    "pix2tex": "pix2tex",
    "Qwen": "Qwen",
    "YourOCR": "YourOCR",
    "dotsOCR": "dotsOCR",
    "mathnetR": "MathNet",
    "texteller": "texteller",
    "gpt4mini": "gpt4mini",
    "MathMLOCRv0": "MathMLOCRv0",
    "MathMLOCRv1": "MML-Net",
    "MathMLOCRv1BIN": "MathMLOCRv1BIN"
}

dataset_rename_map = {
    "EPOv0": "PatentME-OCR",
    "Lumibenchv1": "Lumibenchv1",
    "im2latexGRC": "KYS",
    "i2lcleanGS": "i2l100k",
}

def plot_heatmaps(metrics, data_for_heatmaps, models, datasets, output_path):
    n_rows, n_cols = len(metrics), 1
    #figsize = (12, 9.5 / 2 * len(metrics))
    figsize = (10, 2.8 * len(metrics))
    figsize = (12, 7* len(metrics))
    fig, axes = plt.subplots(n_rows, n_cols, figsize=figsize, constrained_layout=True)
    if n_rows == 1:
        axes = [axes]

    heatmap_cmap = LinearSegmentedColormap.from_list("white_to_forestgreen", ["honeydew", "forestgreen"], N=256)

    for i, metric in enumerate(metrics):
        df_metric = pd.DataFrame(data_for_heatmaps[metric], columns=["Dataset", "Model", "Value"])
        #sort the rows by the values in the last column (the last dataset)

        pivot = df_metric.pivot(index="Model", columns="Dataset", values="Value")

        pivot = pivot.reindex(columns=datasets)
        pivot.rename(columns={"im2latexGRC": "KYS"}, inplace=True)
        pivot.rename(columns=metric_name_map, inplace=True)
        pivot = pivot.reindex(models)
        pivot.rename(index=model_rename_map, inplace=True)
        pivot.rename(columns=dataset_rename_map, inplace=True)

        #pivot["Average"] = pivot.mean(axis=1)

        #i also want the average per dataset
        #pivot.loc["Average"] = pivot.mean(axis=1)

        # #pivot again the whole matrix i want dataset in row and models in cols
        # pivot = pivot.T
        
        # #now sort the rows by the values in the last column (the last model)
        # pivot = pivot.sort_values(by=pivot.columns[-1], ascending=False)

        ax = axes[i]
        sns.heatmap(
            pivot,
            annot=True,
            #FMT as percentages with 1 decimal and the symbol
                fmt=".1%",

            cmap=heatmap_cmap,
            cbar_kws={"label": metric},
            annot_kws={"fontsize": 18},
            ax=ax,
        )

        #add a bold black line before the last row and last column
        ax.axhline(y=len(pivot)-1, color='black', linewidth=4)
        ax.axvline(x=len(pivot.columns)-1, color='black', linewidth=4)

        title = metric_name_map.get(metric, metric)
        ax.set_title(title, fontsize=20)
        ax.set_xlabel("Model", fontsize=18)
        ax.set_ylabel("Dataset", fontsize=18)
        ax.tick_params(axis='x', labelsize=14)#, rotation=45)
        ax.tick_params(axis='y', labelsize=14)
        ax.set_yticklabels(ax.get_yticklabels(), rotation=0)
        ax.collections[0].colorbar.set_label("", fontsize=18)
        
        print(f"Heatmap for {metric_name_map.get(metric, metric)}:")
        print(pivot)


        for lbl in ax.get_xticklabels():
            x, y = lbl.get_position()
            lbl.set_position((x - 0.1, y))

    plt.suptitle("Heatmaps of Metrics Across Models and Datasets (%)", fontsize=24)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=300)


if __name__ == "__main__":
    args = parse_args()

    models = args.models or discover_models(args.pred_root)
    datasets = args.datasets or discover_datasets(args.pred_root, models)
    metrics = args.metrics or ["metric_lg_D_E_symlg", "metric_lg_exact_match"]

    if not models:
        raise ValueError(f"No models found under {args.pred_root}")
    if not datasets:
        raise ValueError(f"No datasets found under {args.pred_root}")

    data_for_heatmaps, _ = load_metrics_data(models, datasets, metrics)
    plot_heatmaps(metrics, data_for_heatmaps, models, datasets, args.output)

#%%
def plot_heatmap_MANU(data_for_heatmaps, models, datasets):

    # =========================================================
    # Global font sizes
    # =========================================================

    TITLE_SIZE = 28
    AXIS_LABEL_SIZE = 24
    TICK_SIZE = 20
    ANNOT_SIZE = 24
    SUPTITLE_SIZE = 32

    # =========================================================
    # Dataset order
    # =========================================================

    main_datasets = [
        "i2lcleanGS",   # displayed as i2l100k
        "i2lv2",
        "IBEM",
        "ME20k",
    ]

    patentme_dataset = "EPOv0"

    ordered_datasets = [
        d for d in main_datasets + [patentme_dataset]
        if d in datasets
    ]

    # =========================================================
    # 1. HYBRID VISUAL EXACT MATCH
    # =========================================================

    latex_metric = "metric_lateximage_exact_match"
    mml_metric = "metric_mmlimage_exact_match"

    df_latex = pd.DataFrame(
        data_for_heatmaps[latex_metric],
        columns=["Dataset", "Model", "Value"]
    )

    df_mml = pd.DataFrame(
        data_for_heatmaps[mml_metric],
        columns=["Dataset", "Model", "Value"]
    )

    # Start from LaTeX-image Exact Match
    df_hybrid = df_latex.copy()

    # ---------------------------------------------------------
    # MML-Net row -> MML-image Exact Match
    # ---------------------------------------------------------

    for _, row in df_mml[
        df_mml["Model"] == "MathMLOCRv1"
    ].iterrows():

        mask = (
            (df_hybrid["Model"] == "MathMLOCRv1") &
            (df_hybrid["Dataset"] == row["Dataset"])
        )

        df_hybrid.loc[mask, "Value"] = row["Value"]

    # ---------------------------------------------------------
    # PatentME-OCR column -> MML-image Exact Match
    # ---------------------------------------------------------

    for _, row in df_mml[
        df_mml["Dataset"] == patentme_dataset
    ].iterrows():

        mask = (
            (df_hybrid["Dataset"] == patentme_dataset) &
            (df_hybrid["Model"] == row["Model"])
        )

        df_hybrid.loc[mask, "Value"] = row["Value"]

    # =========================================================
    # Pivot
    # =========================================================

    pivot_hybrid = df_hybrid.pivot(
        index="Model",
        columns="Dataset",
        values="Value"
    )

    # IMPORTANT:
    # Only keep the models that were explicitly passed to the
    # function.
    pivot_hybrid = pivot_hybrid.reindex(
        index=models,
        columns=ordered_datasets
    )

    # =========================================================
    # Sort ONLY the existing models
    # =========================================================

    sorting_datasets = [
        d for d in main_datasets
        if d in pivot_hybrid.columns
    ]

    # Average performance over the four main datasets
    model_scores = pivot_hybrid[
        sorting_datasets
    ].mean(axis=1)

    # Worst -> best
    sorted_models = model_scores.sort_values(
        ascending=True
    ).index.tolist()

    #actually i want this order :
    #['texteller', 'pix2tex',  'mathnetR','Qwen',  'dotsOCR', 'MathMLOCRv1']
    sorted_models = ['texteller', 'pix2tex', 'mathnetR', 'Qwen', 'dotsOCR', 'MathMLOCRv1']

    # ---------------------------------------------------------
    # MML-Net ALWAYS LAST
    # ---------------------------------------------------------

    mml_model = "MathMLOCRv1"

    sorted_models = [
        model
        for model in sorted_models
        if model != mml_model
    ]

    if mml_model in models:
        sorted_models.append(mml_model)

    # Apply final model order
    pivot_hybrid = pivot_hybrid.reindex(
        index=sorted_models
    )

    # =========================================================
    # Rename
    # =========================================================

    pivot_hybrid.rename(
        columns={"im2latexGRC": "KYS"},
        inplace=True
    )

    pivot_hybrid.rename(
        columns=metric_name_map,
        inplace=True
    )

    pivot_hybrid.rename(
        index=model_rename_map,
        inplace=True
    )

    pivot_hybrid.rename(
        columns=dataset_rename_map,
        inplace=True
    )

    # =========================================================
    # Figure
    # =========================================================

    fig, axes = plt.subplots(
        2,
        1,
        figsize=(14, 16),
        constrained_layout=True
    )

    heatmap_cmap = LinearSegmentedColormap.from_list(
        "white_to_forestgreen",
        ["honeydew", "forestgreen"],
        N=256
    )

    # =========================================================
    # 1. VISUAL EXACT MATCH HYBRID
    # =========================================================

    ax = axes[0]

    sns.heatmap(
        pivot_hybrid,
        annot=True,
        fmt=".1%",
        cmap=heatmap_cmap,
        cbar=False,
        annot_kws={"fontsize": ANNOT_SIZE},
        ax=ax,
    )
    print("pivot hybrid")

    print(pivot_hybrid)
    # Line before MML-Net
    ax.axhline(
        y=len(pivot_hybrid) - 1,
        color="black",
        linewidth=4
    )

    # Line before PatentME-OCR
    ax.axvline(
        x=len(pivot_hybrid.columns) - 1,
        color="black",
        linewidth=4
    )

    ax.set_title(
        "Visual Exact Match (Hybrid)",
        fontsize=TITLE_SIZE
    )

    ax.set_xlabel(
        "Dataset",
        fontsize=AXIS_LABEL_SIZE
    )

    ax.set_ylabel(
        "Model",
        fontsize=AXIS_LABEL_SIZE
    )

    ax.tick_params(
        axis="x",
        labelsize=TICK_SIZE
    )

    ax.tick_params(
        axis="y",
        labelsize=TICK_SIZE
    )

    ax.set_yticklabels(
        ax.get_yticklabels(),
        rotation=0
    )

    # =========================================================
    # 2. LABELGRAPH EXACT MATCH
    # =========================================================

    metric = "metric_lg_exact_match"

    df_metric = pd.DataFrame(
        data_for_heatmaps[metric],
        columns=["Dataset", "Model", "Value"]
    )

    pivot_lg = df_metric.pivot(
        index="Model",
        columns="Dataset",
        values="Value"
    )

    # Same datasets AND same model order
    pivot_lg = pivot_lg.reindex(
        index=sorted_models,
        columns=ordered_datasets
    )

    pivot_lg.rename(
        columns={"im2latexGRC": "KYS"},
        inplace=True
    )

    pivot_lg.rename(
        columns=metric_name_map,
        inplace=True
    )

    pivot_lg.rename(
        index=model_rename_map,
        inplace=True
    )

    pivot_lg.rename(
        columns=dataset_rename_map,
        inplace=True
    )

    # ---------------------------------------------------------
    # Plot
    # ---------------------------------------------------------

    ax = axes[1]

    sns.heatmap(
        pivot_lg,
        annot=True,
        fmt=".1%",
        cmap=heatmap_cmap,
        cbar=False,
        annot_kws={"fontsize": ANNOT_SIZE},
        ax=ax,
    )
    print("pivot lg")
    print(pivot_lg)

    # Line before MML-Net
    ax.axhline(
        y=len(pivot_lg) - 1,
        color="black",
        linewidth=4
    )

    # Line before PatentME-OCR
    ax.axvline(
        x=len(pivot_lg.columns) - 1,
        color="black",
        linewidth=4
    )

    ax.set_title(
        "LabelGraph Exact Match",
        fontsize=TITLE_SIZE
    )

    ax.set_xlabel(
        "Dataset",
        fontsize=AXIS_LABEL_SIZE
    )

    ax.set_ylabel(
        "Model",
        fontsize=AXIS_LABEL_SIZE
    )

    ax.tick_params(
        axis="x",
        labelsize=TICK_SIZE
    )

    ax.tick_params(
        axis="y",
        labelsize=TICK_SIZE
    )

    ax.set_yticklabels(
        ax.get_yticklabels(),
        rotation=0
    )

    # =========================================================
    # X-label positioning
    # =========================================================

    for ax in axes:
        for lbl in ax.get_xticklabels():
            x, y = lbl.get_position()
            lbl.set_position((x - 0.1, y))

    # =========================================================
    # Global title
    # =========================================================

    plt.suptitle(
        "Visual and LabelGraph Exact Match Across Models and Datasets (%)",
        fontsize=SUPTITLE_SIZE
    )

    # =========================================================
    # Save
    # =========================================================

    save_path = "heatmap_MANU.pdf"

    plt.savefig(
        save_path,
        dpi=300,
        bbox_inches="tight"
    )

    plt.show()

    # =========================================================
    # Print ordering
    # =========================================================

    print("\nModel performance used for sorting:")
    print(
        model_scores
        .sort_values(ascending=True)
        .to_string()
    )

    print("\nFinal model order:")
    print(sorted_models)

    print("\nFinal dataset order:")
    print(ordered_datasets)


def print_heatmap_as_df(metrics, data_for_heatmaps, models, datasets):
    for metric in metrics:
        df_metric = pd.DataFrame(data_for_heatmaps[metric], columns=["Dataset", "Model", "Value"])
        pivot = df_metric.pivot(index="Model", columns="Dataset", values="Value")
        pivot = pivot.reindex(columns=datasets)
        pivot.rename(columns={"im2latexGRC": "KYS"}, inplace=True)
        pivot.rename(columns=metric_name_map, inplace=True)
        pivot = pivot.reindex(models)
        print(f"Heatmap for {metric_name_map.get(metric, metric)}:")
        print(pivot)
        print("\n")