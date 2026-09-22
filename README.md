# PiE-MER

PiE-MER evaluates math OCR systems across several representations:

- LaTeX
- MathML
- cleaned MathML
- MathML image
- LaTeX image
- LabelGraph

Paper: [https://hal.science/hal-05172571](https://hal.science/hal-05172571)

LabelGraph reference: [https://gitlab.com/dprl/lgeval#symlg](https://gitlab.com/dprl/lgeval#symlg)

## Requirements

- Python 3.8+
- Node.js >= 14
- npm

## Quick Start

1. Load the environment:

   ```bash
   source env.sh
   ```

2. Install dependencies:

   ```bash
   make setup
   ```

3. Run the full benchmark pipeline:

   ```bash
   python3 run_eval.py --models pix2tex MathMLOCRv1 --datasets PiEMER_sample --source auto
   ```

## Main Entry Points

### 1. Full evaluator

`run_eval.py` is the top-level driver. It runs the full benchmark pipeline through `run_benchmark.py`, which then calls the scripts under `docs/`.

Example:

```bash
python run_eval.py --models pix2tex --datasets PiEMER_sample --source latex
python run_eval.py --models pix2tex MathMLOCRv1 --datasets EPOv0 --source auto
```

Use `--source auto` when you mix Latex-style datasets and MathML-style datasets. Datasets starting with `Lumi`, `EPO`, or `Verif` are treated as `mml`; the others are treated as `latex`.

### 2. Global heatmaps

`global_eval/generate_heatmaps.py` builds summary heatmaps from the results stored in `data/pred`.

Example:

```bash
python global_eval/generate_heatmaps.py --output global_eval/heatmaps.png
```

Optional overrides:

```bash
python global_eval/generate_heatmaps.py --models pix2tex MathMLOCRv1 --datasets PiEMER_sample EPOv0 --metrics metric_cleanedmml_levenshtein_token_normalized

### 3. Interactive Bokeh report

`features_viz/generate_bokeh_plot_from_features_and_metrics.py` generates the interactive report with point selection, image previews, and metric summaries.

The simplest way to run it is the shell wrapper:

```bash
bash docs/do_bokeh.sh . EPOv0 pix2tex
```

You can also call the Python script directly if you already know the paths it needs:

```bash
python features_viz/generate_bokeh_plot_from_features_and_metrics.py \
  plots \
  data/GT/EPOv0/GT_test_EPOv0_features \
  data/pred/dotsOCR/EPOv0 \
  data/HF/EPOv0_Dataset_HF \
  data/GT/EPOv0/GT_test_EPOv0_mml_cleaned \
  data/pred/dotsOCR/EPOv0/pred_dotsOCR_EPOv0_tex \
  data/pred/dotsOCR/EPOv0/pred_dotsOCR_EPOv0_mml \
  data/pred/dotsOCR/EPOv0/pred_dotsOCR_EPOv0_mml_cleaned \
  data/pred/dotsOCR/EPOv0/pred_dotsOCR_EPOv0_mml_cleaned_img \
  features/features_info.json \
  0.01 \
  EPOv0 \
  0.1 \
  0.3
```

## Outputs

For a model/dataset pair, the benchmark stores results under `data/pred/<model>/<dataset>/`.

files include:

- `pred_<model>_<dataset>_*` for predictions in multiple modalities
- `summary/averaged_metrics.csv` for aggregated scores
- `summary/performance_summary.txt` for a text summary
- `summary/<model>_<dataset>_performance.png` for a small plot

The bokeh report writes HTML files under `plots/`, and the heatmap generator writes `global_eval/heatmaps.png` by default.

## Configuration registry

The project uses a single registry file: `configs/project_registry.json`.

It contains the canonical list of:
- datasets and their DPI
- models and their DPI


## Adding a Dataset

Datasets can be imported from `source_data/` and should provide:

- a folder of images
- a CSV with at least `latex` and `img_name`

Import a dataset with:

```bash
python3 conversions/create_hf_dataset.py \
  --image_folder source_data/datasetName \
  --csv_path source_data/datasetName.csv \
  --dpi 200
```

and register it in `configs/project_registry.json` with the same name.

## Adding a Model

1. Create `models/modelName_model.py`
2. Implement the load and predict functions
3. Register the model in `configs/project_registry.json`
