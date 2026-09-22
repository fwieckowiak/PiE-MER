#!/bin/bash

# Set model and dataset as variables
path_to_project=$1
dataset=$2
model=$3


# Define paths for GT and predictions
path_to_HF="${path_to_project}/data/HF/${dataset}_Dataset_HF"
path_to_GT_tex="${path_to_project}/data/GT/${dataset}/GT_test_${dataset}_tex"
path_to_GT_mml="${path_to_project}/data/GT/${dataset}/GT_test_${dataset}_mml"
path_to_GT_lg="${path_to_project}/data/GT/${dataset}/GT_test_${dataset}_lg"
path_to_pred_tex="${path_to_project}/data/pred/${model}/${dataset}/pred_${model}_${dataset}_tex"
path_to_pred_mml="${path_to_project}/data/pred/${model}/${dataset}/pred_${model}_${dataset}_mml"
path_to_pred_lg="${path_to_project}/data/pred/${model}/${dataset}/pred_${model}_${dataset}_lg"
path_to_pred="${path_to_project}/data/pred/${model}/${dataset}"
path_to_summary="${path_to_project}/data/pred/${model}/${dataset}/summary"

python3 ${path_to_project}/global_eval/agglomerate_metrics.py \
    ${path_to_GT_tex} \
    ${path_to_pred}


python3 ${path_to_project}/evaluation/calculate_summary_csv.py \
    ${path_to_summary}