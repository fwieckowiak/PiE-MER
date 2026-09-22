#!/bin/bash

# Usage: ./add_dataset.sh <path_to_project> <dataset> [--source latex|mml]

# --- Arguments ---
path_to_project=$1
dataset=$2
source_type="latex"  # default

if [ "$3" == "--source" ]; then
    source_type=$4
fi

# --- Paths ---
path_to_GT_tex="${path_to_project}/data/GT/${dataset}/GT_test_${dataset}_tex"
path_to_GT_mml="${path_to_project}/data/GT/${dataset}/GT_test_${dataset}_mml"
path_to_GT_lg="${path_to_project}/data/GT/${dataset}/GT_test_${dataset}_lg"
path_to_HF="${path_to_project}/data/HF/${dataset}_Dataset_HF"
path_to_feature_output="${path_to_project}/data/GT/${dataset}/GT_test_${dataset}_features"

# --- Step 1: Copy dataset ---
if [ -d "${path_to_HF}" ]; then
    echo "Skipping: ${path_to_HF} already exists."
else
    echo "Missing dataset !!"
    #raise error
    echo "Please copy the dataset to ${path_to_HF}."
    echo "The dataset should be in the format of HF (Hugging Face) dataset."
    echo "use create_hf_dataset.sh to create the HF dataset."
    #stop the program
    exit 1
fi

# --- Step 2: Processing based on source type ---
if [ "$source_type" == "latex" ]; then
    echo "==> Source is LaTeX"

    # HF to GT tex
    if [ -d "${path_to_GT_tex}" ]; then
        echo "Skipping: ${path_to_GT_tex} already exists."
    else
        echo "Converting HF to GT tex..."
        python3 "${path_to_project}/conversions/convert_HF_to_GT_tex.py" \
            "${path_to_HF}" \
            "${path_to_GT_tex}"
    fi

    # GT tex to MML
    if [ -d "${path_to_GT_mml}" ]; then
        echo "Skipping: ${path_to_GT_mml} already exists."
    else
        echo "Converting GT tex to mml..."
        python3 "${path_to_project}/conversions/latex_2_mml_threadfix.py" \
            "${path_to_GT_tex}" \
            "${path_to_GT_mml}"
    fi
    #MML to mml cleaned
    if [ -d "${path_to_GT_mml}_cleaned" ]; then
        echo "Skipping: ${path_to_GT_mml}_cleaned already exists."
    else
        echo "Cleaning predictions from mml..."
        python3 ${path_to_project}/conversions/mml_cleaner.py \
            ${path_to_GT_mml}

    fi


    # MML to images
    if [ -d "${path_to_GT_mml}_cleaned_img" ]; then
        echo "Skipping: ${path_to_GT_mml}_cleaned_img already exists."
    else
        echo "Converting mml to images..."
            #call mml_2_png.js with node
            node -v
            node "${path_to_project}/conversions/mml_2_png.js" \
            "${path_to_GT_mml}_cleaned"
    fi

    # MML to LG
    if [ -d "${path_to_GT_lg}" ]; then
        echo "Skipping: ${path_to_GT_lg} already exists."
    else
        echo "Converting mml to lg..."
        python3 "${path_to_project}/conversions/mml_2_lg.py" \
            "${path_to_GT_mml}_cleaned" \
            "${path_to_GT_lg}"
    fi

    # TeX to images
    if [ -d "${path_to_GT_tex}_img" ]; then
        echo "Skipping: ${path_to_GT_tex}_img already exists."
    else
        echo "Converting tex to images..."
        python3 "${path_to_project}/conversions/tex2images_bis.py" \
            "${path_to_GT_tex}" \
            "${path_to_GT_tex}_img"
    fi

elif [ "$source_type" == "mml" ]; then
    echo "==> Source is MathML"

    # HF to GT mml
    if [ -d "${path_to_GT_mml}" ]; then
        echo "Skipping: ${path_to_GT_mml} already exists."
    else
        echo "Converting HF to GT mml..."
        python3 "${path_to_project}/conversions/convert_HF_to_GT_mml.py" \
            "${path_to_HF}" \
            "${path_to_GT_mml}"
    fi

    #MML to mml cleaned

    if [ -d "${path_to_GT_mml}_cleaned" ]; then
        echo "Skipping: ${path_to_GT_mml}_cleaned already exists."
    else
        echo "Cleaning predictions from mml..."
        python3 ${path_to_project}/conversions/mml_cleaner.py \
            ${path_to_GT_mml}

    fi
    
    # MML to LG
    if [ -d "${path_to_GT_lg}" ]; then
        echo "Skipping: ${path_to_GT_lg} already exists."
    else
        echo "Converting mml to lg..."
        python3 "${path_to_project}/conversions/mml_2_lg.py" \
            "${path_to_GT_mml}_cleaned" \
            "${path_to_GT_lg}"
    fi

    # MML to images
    if [ -d "${path_to_GT_mml}_cleaned_img" ]; then
        echo "Skipping: ${path_to_GT_mml}_cleaned_img already exists."
    else
        echo "Converting mml to images..."
            #call mml_2_png.js with node

            node "${path_to_project}/conversions/mml_2_png.js" \
            "${path_to_GT_mml}_cleaned"
    fi

    # Create placeholder for tex folder
    if [ -d "${path_to_GT_tex}" ]; then
        echo "Skipping: tex placeholder folder already exists."
    else
        echo "Creating tex placeholder folder..."
        python3 "${path_to_project}/conversions/create_latex_placeholder.py" \
            "${path_to_GT_tex}" \
            "${path_to_GT_mml}"
    fi

else
    echo "Invalid source type: '$source_type'. Use 'latex' or 'mml'."
    exit 1
fi

# --- Step 3: Feature calculation ---
echo "Calculating features..."
python3 "${path_to_project}/features/calculate_all_feat.py" \
    "${path_to_GT_tex}" \
    "${path_to_GT_mml}_cleaned" \
    "${path_to_GT_lg}" \
    "${path_to_HF}" \
    "${path_to_feature_output}"

echo "All commands executed successfully."
