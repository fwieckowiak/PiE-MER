#%%
from utils import save_csv
from datasets import load_from_disk
import pandas as pd
import sys
import os

def generate_features(path_to_relevant_data):
    L_files_in_dir = os.listdir(path_to_relevant_data)
    data_for_df = []
    #create empty dataframe columns=['file_name', 'feature_1']
    for file in L_files_in_dir:
        #save file name and feature_1 is the first letter of the file name
        data_for_df.append([file, file[0]])
    df = pd.DataFrame(data_for_df, columns=['file_name', 'feature_1'])

    return df

if __name__ == "__main__":
    """
    This script generates a feature dataframe with two columns, 'file_name' and 'feature_1'. 
    'file_name' is the name of the file, and 'feature_1' is the first letter of the file name.
    Parameters:
    sys.argv[1]: path to the directory containing the relevant files
    sys.argv[2]: path to the directory where the output dataframe should be saved
    """
    #use sys.argv to get path to relevant data
    path_to_relevant_data = sys.argv[1]
    path_to_save_dir = sys.argv[2]
    df = generate_features(path_to_relevant_data)
    feature_type = "template"
    save_csv(df,feature_type,path_to_save_dir)

