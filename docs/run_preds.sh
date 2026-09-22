#!/bin/bash

# Set model and dataset as variables
path_to_project=$1
dataset=$2
model=$3
source_type="latex"  # default

# Usage: ./add_dataset.sh <path_to_project> <dataset> <model> [--source latex|mml] [--mml_ocr]


if [ "$4" == "--source" ]; then
    source_type=$5
fi


# Define paths for GT and predictions
path_to_HF="${path_to_project}/data/HF/${dataset}_Dataset_HF"
path_to_GT_tex="${path_to_project}/data/GT/${dataset}/GT_test_${dataset}_tex"
path_to_GT_mml="${path_to_project}/data/GT/${dataset}/GT_test_${dataset}_mml"
path_to_GT_lg="${path_to_project}/data/GT/${dataset}/GT_test_${dataset}_lg"
path_to_pred_tex="${path_to_project}/data/pred/${model}/${dataset}/pred_${model}_${dataset}_tex"
path_to_pred_mml="${path_to_project}/data/pred/${model}/${dataset}/pred_${model}_${dataset}_mml"
path_to_pred_lg="${path_to_project}/data/pred/${model}/${dataset}/pred_${model}_${dataset}_lg"

# Run models
#

#if the output dir already exists, skip
# if [ -d "${path_to_pred_tex}" ]; then
#     echo "Skipping: ${path_to_pred_tex} already exists."
# else
# Convert predictions to tex
python3 ${path_to_project}/models/${model}_model.py \
    ${path_to_HF} \
    ${path_to_pred_tex}

# fi


# Convert predictions to mml and lg, and same
if [ -d "${path_to_pred_mml}" ]; then
    echo "Skipping: ${path_to_pred_mml} already exists."
else
    #if there is "MathML" in the model name, add "--mml_ocr" to the command
    if [[ "$model" == *"MathML"* ]]; then
        ocr_type="--mml_ocr"
        echo "Model name contains 'MathML', using mml_ocr option for conversion."
    else
        ocr_type=""
    fi

    python3 ${path_to_project}/conversions/latex_2_mml_threadfix.py \
        ${path_to_pred_tex} \
        ${path_to_pred_mml} \
        ${ocr_type}
fi



if [ -d "${path_to_pred_mml}_cleaned" ]; then
    echo "Skipping: ${path_to_pred_mml}_cleaned already exists."
else
    echo "Cleaning predictions from mml..."
    python3 ${path_to_project}/conversions/mml_cleaner.py \
        ${path_to_pred_mml}

fi



# if [ -d "${path_to_pred_lg}" ]; then
#     echo "Removing existing folder: ${path_to_pred_lg}"
#     rm -rf "${path_to_pred_lg}"
# fi

# python3 ${path_to_project}/conversions/mml_2_lg.py \
#     ${path_to_pred_mml} \
#     ${path_to_pred_lg}
    
if [ -d "${path_to_pred_lg}" ]; then
    echo "Skipping: ${path_to_pred_lg} already exists."
else
    python3 ${path_to_project}/conversions/mml_2_lg.py \
        ${path_to_pred_mml} \
        ${path_to_pred_lg}
fi

#Convert predictions to images
if [ -d "${path_to_project}/data/pred/${model}/${dataset}/pred_${model}_${dataset}_tex_img" ]; then
     echo "Skipping: ${path_to_project}/data/pred/${model}/${dataset}/pred_${model}_${dataset}_tex_img already exists."
else
if [[ "$model" == *"MathML"* ]]; then
        ocr_type="--mml_ocr"
        echo "Model name contains 'MathML', using mml_ocr option for conversion tex2images."
    else
        ocr_type=""
    fi
python3 ${path_to_project}/conversions/tex2images_bis.py \
    ${path_to_pred_tex} \
    ${path_to_project}/data/pred/${model}/${dataset}/pred_${model}_${dataset}_tex_img \
    ${ocr_type}
fi


#Convert predictions to images mml

if [ -d "${path_to_project}/data/pred/${model}/${dataset}/pred_${model}_${dataset}_mml_cleaned_img" ]; then
     echo "Skipping: ${path_to_project}/data/pred/${model}/${dataset}/pred_${model}_${dataset}_mml_cleaned_img already exists."
else
 
 
 node "${path_to_project}/conversions/mml_2_png.js" \
    "${path_to_pred_mml}_cleaned" 
fi