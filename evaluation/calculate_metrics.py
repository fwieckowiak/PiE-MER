import glob
import sys
import os

if __name__ == "__main__":
    PATH_EVALUATION_SCRIPTS = "evaluation"

    # Collect all metric scripts
    L_metric_scripts = []
    for file in os.listdir(PATH_EVALUATION_SCRIPTS):
        if file.endswith("_metrics.py"):
            L_metric_scripts.append(os.path.join(PATH_EVALUATION_SCRIPTS, file))

    FORCE_REDO = False

    # Parse CLI args
    path_to_GT_tex         = sys.argv[1]
    path_to_GT_mml         = sys.argv[2]
    path_to_GT_lg          = sys.argv[3]
    path_to_GT_tex_img     = sys.argv[4]
    path_to_GT_mml_img     = sys.argv[5]

    path_to_pred_tex       = sys.argv[6]
    path_to_pred_mml       = sys.argv[7]
    path_to_pred_lg        = sys.argv[8]
    path_to_pred_tex_img   = sys.argv[9]
    path_to_pred_mml_img   = sys.argv[10]

    path_to_output         = sys.argv[11]
    path_to_GT_cleaned_mml = sys.argv[12]
    path_to_pred_cleaned_mml = sys.argv[13]

    if not os.path.exists(path_to_output):
        os.makedirs(path_to_output)

    # Remove existing CSVs if forced
    if FORCE_REDO:
        for f in os.listdir(path_to_output):
            if f.endswith(".csv"):
                os.remove(os.path.join(path_to_output, f))

    # Get output filenames
    L_csv_files_in_output_dir = [
        f for f in os.listdir(path_to_output) if f.endswith(".csv")
    ]

    # Map modality to inputs
    script_type_paths = {
        "latex":       (path_to_GT_tex, path_to_pred_tex),
        "mml":         (path_to_GT_mml, path_to_pred_mml),
        "labelgraph":       (path_to_GT_lg, path_to_pred_lg, "fasteval"),
        "lateximage": (path_to_GT_tex_img, path_to_pred_tex_img),
        "mmlimage":   (path_to_GT_cleaned_mml+"_img", path_to_pred_cleaned_mml+"_img"),
        "cleanedmml": (path_to_GT_cleaned_mml, path_to_pred_cleaned_mml),
    }


    #for each [0] and [1] in script_type_paths
    #check if the folder exists
    #if it doesnt exist, remove the row from script_type_paths

    for script_type in list(script_type_paths.keys()):
        paths = script_type_paths[script_type]
        for path in paths[0:2]:
            if not os.path.exists(path):
                print(f"Skipping '{script_type}' — no data found at '{path}'.")
                del script_type_paths[script_type]
                break

                


    # Run scripts
    for metric_script in L_metric_scripts:
        script_name = os.path.basename(metric_script).replace("_metrics.py", "")
        for script_type, paths in script_type_paths.items():
            if script_type == script_name:
                already_exists = any(file.split("-")[1] == script_type for file in L_csv_files_in_output_dir)
                if already_exists:
                    print(f"Skipping '{script_type}' — already evaluated.")
                    for f in L_csv_files_in_output_dir:
                        if script_type == f.split("-")[1]:
                            print(f"  ↳ Existing: {f}")
                    break
                # Build and run command
                print("DEBUG 1")
                cmd = f"python3 {metric_script} {' '.join(paths)} {path_to_output}"
                print(f"Running: {cmd}")
                os.system(cmd)
                break

