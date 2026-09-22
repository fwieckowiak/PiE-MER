#%%
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from bench_MER_HF.utils import save_csv
from datasets import load_from_disk
import pandas as pd

from xml.etree import ElementTree as ET


#%%


def compute_features(label_graph_content, label_graph_name):
    # Parse nodes and relations from content
    nodes = [line for line in label_graph_content if line.startswith("O,")]
    relations = [line for line in label_graph_content if line.startswith("R,")]
    
    # Compute basic node and relation features
    num_nodes = len(nodes)
    num_relations = len(relations)
    relation_types = [line.split(",")[3].strip() for line in relations]
    unique_relation_types = len(set(relation_types))

    # Compute graph density
    graph_density = num_relations / (num_nodes * (num_nodes - 1)) if num_nodes > 1 else 0
    
    # Compute operator-variable ratio
    node_labels = [line.split(",")[2].strip() for line in nodes]
    operator_count = sum(1 for label in node_labels if label in ["+", "-", "=", "*", "/"])
    variable_count = sum(1 for label in node_labels if label.isalpha())
    operator_variable_ratio = operator_count / variable_count if variable_count > 0 else 0
    
    return {
        "file_name": label_graph_name,
        "feature_lg_num_nodes": num_nodes,
        "feature_lg_num_relations": num_relations,
        "feature_lg_avg_node_degree": num_relations / num_nodes if num_nodes > 0 else 0,
        "feature_lg_unique_relation_types": unique_relation_types,
        "feature_lg_graph_density": graph_density,
        "feature_lg_operator_to_variable_ratio": operator_variable_ratio
    }

def generate_features(path_to_relevant_data):
    import tqdm
    results = []
    L_files_in_dir = os.listdir(path_to_relevant_data)

    for file in tqdm.tqdm(L_files_in_dir, desc="Processing files"):
        with open(os.path.join(path_to_relevant_data, file), "r") as f:
            content = f.readlines()
            result = compute_features(content, file)
            results.append(result)


    df = pd.DataFrame(results)

    return df

if __name__ == "__main__":
    #use sys.argv to get path to relevant data
    path_to_relevant_data = sys.argv[1]
    path_to_save_dir = sys.argv[2]
    df = generate_features(path_to_relevant_data)
    feature_type = "label-graphs"
    save_csv(df,feature_type,path_to_save_dir)


# %%
