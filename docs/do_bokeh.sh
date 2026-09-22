# Set model and dataset as variables
path_to_project=$1
dataset=$2
model=$3




if [ "$dataset" = "realFormula" ]; then
    keep_ratio=1
elif [ "$dataset" = "Lumibenchv0" ]; then
    keep_ratio=0.002
elif [ "$dataset" = "EPOv0" ]; then
    keep_ratio=0.01
else
    keep_ratio=0.25
fi


python3 ${path_to_project}/features_viz/generate_bokeh_plot_from_features_and_metrics.py \
    ${path_to_project}/plots \
    ${path_to_project}/data/GT/${dataset}/GT_test_${dataset}_features  \
    ${path_to_project}/data/pred/${model}/${dataset} \
    ${path_to_project}/data/HF/${dataset}_Dataset_HF \
    ${path_to_project}/data/GT/${dataset}/GT_test_${dataset}_mml_cleaned \
    ${path_to_project}/data/pred/${model}/${dataset}/pred_${model}_${dataset}_tex \
    ${path_to_project}/data/pred/${model}/${dataset}/pred_${model}_${dataset}_mml \
    ${path_to_project}/data/pred/${model}/${dataset}/pred_${model}_${dataset}_mml_cleaned \
    ${path_to_project}/data/pred/${model}/${dataset}/pred_${model}_${dataset}_mml_cleaned_img \
    ${path_to_project}/features/features_info.json \
    ${keep_ratio} \
    ${dataset} \
    0.1\
    0.3

#once all of the html have been geenrated, i want to add a menu at the top of all of them
#to easily navigate
#for this, i need the dir where the html are located
#it is ${path_to_project}/plots/${dataset}
