#%%i need this py file to evaluate using :
import sys
import os

# Ajoute le dossier src au PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

import os
import sys
#src/lgeval/bin/fasteval "path to lg" "path to GT"
from bench_MER_HF.utils import save_csv
from bench_MER_HF.read_lg_fasteval_raw_metrics import process_raw_metrics
from datetime import datetime
import shutil
def run_fasteval(pred_path, gt_path,eval,save_folder_dir):
    command = f"{path_to_fasteval} {gt_path} {pred_path}"
    print("DEBUG 3")
    print(f"Running command: {command}")
    os.system(command)
    
    #in save_folder_dir, remove any folder that starts with "lgeval_fasteval_pred"
    for file in os.listdir(save_folder_dir):
        if file.startswith("lgeval_fasteval_pred"):
            print("removing directory")
            #remove it and its contents
            shutil.rmtree(os.path.join(save_folder_dir, file))

    folder_GT = gt_path.split("/")[-1]
    folder_pred = pred_path.split("/")[-1]
    original_folder_name = f"Results_{folder_GT}"
    time_now = datetime.now().strftime("%Y%m%d%H%M%S")
    new_folder_name = f"lgeval_{eval}_{folder_pred}_{time_now}"
    new_folder_name = os.path.join(save_folder_dir, new_folder_name)
    #print all
    print(f"Original folder name: {original_folder_name}")
    print(f"New folder name: {new_folder_name}")
    print("Folder GT and pred path are:")
    print(gt_path)
    print(pred_path)

    os.rename(original_folder_name, new_folder_name)
    return new_folder_name




if __name__ == '__main__':
    if len(sys.argv) != 4 and len(sys.argv) != 5:
        print("To run evaluate lgeval_evaluate.py GT_dir target_dir (evaluate OR fasteval) save_folder_dir\n")

    if len(sys.argv) == 5:
        GT_dir = sys.argv[1]
        target_dir = sys.argv[2]
        process = sys.argv[3]
        if process not in ["evaluate", "fasteval"]:
            print("To run evaluate lgeval_evaluate.py GT_dir target_dir (evaluate OR fasteval) save_folder_dir\n")
            sys.exit(1) 
        save_folder_dir = sys.argv[4]
        # Run the conversion
        #here, we run fasteval but use relative path
        path_to_fasteval = f"src/lgeval/bin/{process}"
        print("DEBUG 2")
        new_folder_name = run_fasteval(target_dir, GT_dir,process,save_folder_dir)
        dataset_name = target_dir.split("/")[-2]
        model_name = target_dir.split("/")[-3]

        #now read the metrics from the Raw_metrics.csv in new_folder_name
        path_to_raw_metrics = os.path.join(new_folder_name, "RawMetrics.csv")
        df = process_raw_metrics(path_to_raw_metrics)
        
        feature_type = f"metrics-labelgraph-{dataset_name}-{model_name}"
        save_csv(df, feature_type, save_folder_dir)



#%%