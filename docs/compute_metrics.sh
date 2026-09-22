#!/bin/bash

# Usage: ./compute_metrics.sh <path_to_project> <dataset> <model>

# --- Arguments ---
path_to_project=$1
dataset=$2
model=$3

# --- GT paths ---
path_to_GT_tex="${path_to_project}/data/GT/${dataset}/GT_test_${dataset}_tex"
path_to_GT_mml="${path_to_project}/data/GT/${dataset}/GT_test_${dataset}_mml"
path_to_GT_lg="${path_to_project}/data/GT/${dataset}/GT_test_${dataset}_lg"
path_to_GT_tex_img="${path_to_project}/data/GT/${dataset}/GT_test_${dataset}_tex_img"
path_to_GT_mml_img="${path_to_project}/data/GT/${dataset}/GT_test_${dataset}_mml_img"
path_to_GT_cleaned_mml="${path_to_project}/data/GT/${dataset}/GT_test_${dataset}_mml_cleaned"

# --- Prediction paths ---
path_to_pred_tex="${path_to_project}/data/pred/${model}/${dataset}/pred_${model}_${dataset}_tex"
path_to_pred_mml="${path_to_project}/data/pred/${model}/${dataset}/pred_${model}_${dataset}_mml"
path_to_pred_lg="${path_to_project}/data/pred/${model}/${dataset}/pred_${model}_${dataset}_lg"
path_to_pred_tex_img="${path_to_project}/data/pred/${model}/${dataset}/pred_${model}_${dataset}_tex_img"
path_to_pred_mml_img="${path_to_project}/data/pred/${model}/${dataset}/pred_${model}_${dataset}_mml_img"
path_to_pred_cleaned_mml="${path_to_project}/data/pred/${model}/${dataset}/pred_${model}_${dataset}_mml_cleaned"

# --- Output path ---
path_to_output="${path_to_project}/data/pred/${model}/${dataset}"

# --- Run Python script for metric evaluation ---
python3 "${path_to_project}/evaluation/calculate_metrics.py" \
    "$path_to_GT_tex" \
    "$path_to_GT_mml" \
    "$path_to_GT_lg" \
    "$path_to_GT_tex_img" \
    "$path_to_GT_mml_img" \
    "$path_to_pred_tex" \
    "$path_to_pred_mml" \
    "$path_to_pred_lg" \
    "$path_to_pred_tex_img" \
    "$path_to_pred_mml_img" \
    "$path_to_output" \
    "$path_to_GT_cleaned_mml" \
    "$path_to_pred_cleaned_mml"
