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

datasets = ["Lumibenchv1"]

   
#path_to_project it is the folder above here
path_to_project = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))




for dataset in datasets:
    if "Lumi" in dataset:
        print(f"./add_dataset.sh {path_to_project} {dataset} --source mml")
        os.system(f"./add_dataset.sh {path_to_project} {dataset} --source mml")
    else:
    
        print(f"./add_dataset.sh {path_to_project} {dataset}")
        os.system(f"./add_dataset.sh {path_to_project} {dataset}")
# %%
