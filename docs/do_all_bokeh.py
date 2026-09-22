#%%
#this code runs "add_dataset.sh" for all datasets in the json

#read the json
import os
import json

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH_JSON = os.path.join(PROJECT_ROOT, "configs", "project_registry.json")

with open(PATH_JSON) as f:
    data = json.load(f)

datasets = data["datasets"]
models = data["models"]

#models = ['im2latexGR','mathnetR','pix2tex','pix2texR','texify','texteller']

datasets = ["i2l"]
models = ["MathMLOCRv0","texteller","pix2tex","mathnetR","texify"]

datasets = ["EPOv0"]
models = ["MathMLOCRv1","MathMLOCRv0","texteller","pix2tex","mathnetR","texify"]
datasets = ["VerifOCR34"]

#path_to_project it is the folder above here
path_to_project = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


for dataset in datasets:
    for model in models:
        print(f"./do_bokeh.sh {path_to_project} {dataset} {model}")
        os.system(f"./do_bokeh.sh {path_to_project} {dataset} {model}")



os.system(f"python3 add_menu_to_all_bokehs.py \
    {path_to_project}/plots/{dataset}")


# %%
