# find all files that ends in _features.py next to this file in path_features_scripts

import glob
import sys
import os


if __name__ == "__main__":
    PATH_FEATURES_SCRIPTS = os.path.dirname(os.path.abspath(__file__))

    L_feature_scripts = []
    L_files_in_dir = os.listdir(PATH_FEATURES_SCRIPTS)
    for script in L_files_in_dir:
        if script.endswith("_features.py"):
            L_feature_scripts.append(PATH_FEATURES_SCRIPTS + "/" + script)

    path_to_tex = sys.argv[1]
    path_to_mml = sys.argv[2]
    path_to_lg = sys.argv[3]
    path_to_HF = sys.argv[4]
    path_to_output = sys.argv[5]
    #mkdir path_to_output if it doesnt exists already :
    if not os.path.exists(path_to_output):
        os.makedirs(path_to_output)

    L_files_in_output_dir = os.listdir(path_to_output)
     
    script_type_paths = {
        "latex": path_to_tex,
        "mml": path_to_mml,
        "label": path_to_lg,
        "image": path_to_HF,
    }

    for feature_script in L_feature_scripts:
        for script_type, script_path in script_type_paths.items():
            if script_type in feature_script:
                # Check if there is a matching file in the output directory
                if any(script_type in file for file in L_files_in_output_dir):
                    print(f"A csv with the name matching '{script_type}' already exists in the folder {path_to_output}. Skipping this feature script.")
                    break
                # Execute the script if no matching file was found
                os.system(f"python3 {feature_script} {script_path} {path_to_output}")
                break


