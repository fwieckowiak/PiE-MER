#%%
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from bench_MER_HF.utils import save_csv
from datasets import load_from_disk
import pandas as pd

from xml.etree import ElementTree as ET


#%%


def len_tree(xml_tree):
    #calculate the length of the xml tree in terms of number of tags
    if xml_tree is None or not list(xml_tree):  # If the node has no children
        return 1
    else:
        # Compute the depth of all children and add 1 for the current level
        return 1 + sum(len_tree(child) for child in xml_tree)

def max_depth(xml_tree):
    """
    Calculate the maximum depth of the XML tree by recursively traversing the tree.
    
    Parameters:
    xml_tree (Element): The root of the XML tree.
    
    Returns:
    int: The maximum depth of the XML tree.
    """
    if xml_tree is None or not list(xml_tree):  # If the node has no children
        return 1
    else:
        # Compute the depth of all children and add 1 for the current level
        return 1 + max(max_depth(child) for child in xml_tree)
    
    
def fetures_of_one_eq(content,file):
    #convert the string xml to a tree
    try:
        xml_tree = ET.fromstring(content)
        len_raw_mml = len(content)
        len_mml_tree = len_tree(xml_tree)
        max_depth_raw_eq = max_depth(xml_tree)
        return [len_raw_mml, len_mml_tree, max_depth_raw_eq,content]
    except:
        print("error with ", file)
        print(content)
        print("error")
        return [0,0,0,"error in mml"]

def generate_features(path_to_relevant_data):
    
    import tqdm

    L_files_in_dir = os.listdir(path_to_relevant_data)
    data_for_df = []
    for file in tqdm.tqdm(L_files_in_dir, desc="Processing files"):
        with open(os.path.join(path_to_relevant_data, file), "r") as f:
            content = f.read()
            row = fetures_of_one_eq(content,file)
            
        data_for_df.append([file] + row)
    df = pd.DataFrame(data_for_df, columns=['file_name',
                                            "feature_mml_len_raw_mml",
                                            "feature_mml_len_mml_tree",
                                            "feature_mml_max_depth_mml_tree",
                                            "feature_mml_content"])

    return df

if __name__ == "__main__":
    #use sys.argv to get path to relevant data
    path_to_relevant_data = sys.argv[1]
    path_to_save_dir = sys.argv[2]
    df = generate_features(path_to_relevant_data)
    feature_type = "mml-strings-nostylenoIT"
    save_csv(df,feature_type,path_to_save_dir)


# %%
