#%%
#this file is supposed to get the csv in "path_to_metrics", in which they are csv that represent the metric for each prediction of the model
#and i want to output a clear summary

import os
import pandas as pd
import numpy as np
import glob
import matplotlib.pyplot as plt
import sys

#let's start with a function to import the csvs
def import_csvs(path_to_metrics):
    csvs = glob.glob(os.path.join(path_to_metrics, "*.csv"))
    dfs = []
    for csv in csvs:
        print("Importing CSV: {}".format(csv))
        dfs.append(pd.read_csv(csv))
    return dfs

#all the csvs have a "file_name" col, with a different extension for each
#i want to join all csvs on this column

def join_csvs(dfs, L_all_files):
    # Remove the extension from the file names
    for i in range(len(dfs)):
        print("Initial length of df[{}]: {}".format(i, len(dfs[i])))
        dfs[i]["file_name"] = dfs[i]["file_name"].apply(lambda x: os.path.splitext(x)[0].replace("_basic", ""))
    
    # Ensure all files in L_all_files are present in each DataFrame
    for i in range(len(dfs)):
        df = dfs[i]
        missing_files = [file for file in L_all_files if file not in df["file_name"].values]
        if missing_files:
            # Create DataFrame for missing files
            missing_df = pd.DataFrame({"file_name": missing_files})
            for col in df.columns:
                if col != "file_name":
                    missing_df[col] = np.nan
            # Append missing rows to the original DataFrame
            dfs[i] = pd.concat([df, missing_df], ignore_index=True)
        print("Length after adding missing rows to df[{}]: {}".format(i, len(dfs[i])))
    
    # Merge all DataFrames
    df = dfs[0]
    for i in range(1, len(dfs)):
        df = pd.merge(df, dfs[i], how="outer", on="file_name")
    
    # Reset index to avoid gaps
    df.reset_index(drop=True, inplace=True)
    return df

import shutil

def main(path_to_metrics,path_to_GT):
    save_csv_path = os.path.join(path_to_metrics, "summary", "agglomerated_metrics.csv")
    summary_folder_path = os.path.join(path_to_metrics, "summary")
    FORCE_REDO = True

    if FORCE_REDO:
        if os.path.exists(summary_folder_path):
            # Delete the summary folder and its contents if FORCE_REDO is True
            shutil.rmtree(summary_folder_path)
            print("c0")
    else:
        # If summary folder exists
        if os.path.exists(summary_folder_path):
            print("c1")
            # If the CSV exists, do nothing
            print(save_csv_path)
            if os.path.exists(save_csv_path):
                print("Summary already exists")
                print("c2")
                return
            else:
                print("c3")
                # If the CSV does not exist, delete the summary folder
                shutil.rmtree(summary_folder_path)
        else:
            print("c4")
            # If summary folder does not exist, do nothing
            pass

    

    #create the folder summary if needed
    if not os.path.exists(summary_folder_path):
        os.makedirs(summary_folder_path)

        L_all_files = [os.path.splitext(file)[0] for file in os.listdir(path_to_GT)]

        #remove _basic from L_all_files
        L_all_files = [x.replace("_basic","") for x in L_all_files]
        dfs = import_csvs(path_to_metrics)
        df = join_csvs(dfs,L_all_files)

        df.to_csv(save_csv_path)
        
    
    
if __name__ == "__main__":
    
#
    path_to_metrics = sys.argv[2]
    path_to_GT = sys.argv[1]

    main(path_to_metrics,path_to_GT)
# %%
