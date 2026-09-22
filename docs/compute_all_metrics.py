#%%
#this code runs "add_dataset.sh" for all datasets in the json

#read the json
import os
import json

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH_JSON = os.path.join(PROJECT_ROOT, "configs", "project_registry.json")

with open(PATH_JSON) as f:
    data = json.load(f)


#path_to_project it is the folder above here
path_to_project = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


datasets = data["datasets"]
models = data["models"]

models = ['im2latexGRC','im2latexGR','mathnetR','pix2tex','texteller','texify']


datasets = ["i2l"]
models = ['pix2tex']

datasets = ["i2l"]

for dataset in datasets:
     for model in models:
        print(f"./compute_metrics.sh {path_to_project} {dataset} {model}")
        os.system(f"./compute_metrics.sh {path_to_project} {dataset} {model}")
# %%
