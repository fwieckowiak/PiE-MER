#%%
#this code runs "add_dataset.sh" for all datasets in the json

#read the json
import os
import json

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH_JSON = os.path.join(PROJECT_ROOT, "configs", "project_registry.json")



datasets = ["realFormula"]
#models = ['texify']

TODO = [
    ("i2l", "im2latexG"),
    ("i2l", "im2latexGR"),
    ("i2l", "mathnet"),
    ("i2l", "mathnetR"),
    ("i2l", "pix2tex"),
	("i2l", "pix2texR"),
    ("i2l", "texifyR"),
    ("i2l", "texteller"),
    ("i2l", "textellerR"),
	
	
    ("ME20k", "im2latexG"),
    ("ME20k", "mathnet"),
	
    ("IBEM", "im2latexG"),	
	("IBEM", "im2latexGR"),	
	("IBEM", "mathnet"),	
	("IBEM", "pix2texR"),	
	("IBEM", "textellerR"),	
	
    ("i2l140", "im2latexG"),
    ("i2l140", "im2latexGR"),
    ("i2l140", "mathnet"),
    ("i2l140", "mathnetR"),
    ("i2l140", "pix2tex"),
	("i2l140", "pix2texR"),
	("i2l140", "texify"),
    ("i2l140", "texifyR"),
    ("i2l140", "texteller"),
    ("i2l140", "textellerR"),
	
    ("i2l90", "im2latexG"),
    ("i2l90", "im2latexGR"),
    ("i2l90", "mathnet"),
    ("i2l90", "mathnetR"),
    ("i2l90", "pix2tex"),
	("i2l90", "pix2texR"),
	("i2l90", "texify"),
    ("i2l90", "texifyR"),
    ("i2l90", "texteller"),
    ("i2l90", "textellerR"),
	
    ("i2lv2", "im2latexG"),
    ("i2l90", "im2latexGR"),
    ("i2l90", "pix2tex"),
	("i2l90", "pix2texR"),
	("i2l90", "texify"),
    ("i2l90", "texifyR"),
    ("i2l90", "texteller"),
    ("i2l90", "textellerR"),
]
with open(PATH_JSON) as f:
    data = json.load(f)


datasets = data["datasets"]
models = data["models"]

models = ['im2latexGR','mathnetR','pix2tex','texteller','texify']


models = ["im2latexGRC",'mathnetR','pix2tex','texteller','texify']

models = ['im2latexGRC','im2latexGR','mathnetR','pix2tex','texteller','texify']

datasets = ["i2lcleanGS","i2lGS"]
models = ['pix2tex']

datasets = ["i2l"]
#path_to_project it is the folder above here
path_to_project = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

for dataset in datasets:
    for model in models:

        print(f"./generate_table_summary.sh {path_to_project} {dataset} {model}")
        os.system(f"./generate_table_summary.sh {path_to_project} {dataset} {model}")





# %%
