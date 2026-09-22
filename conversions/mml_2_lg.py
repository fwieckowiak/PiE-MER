#%%
# 
import os
import time
import sys


def get_project_root():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


# Conversion function
def run_conversion(input_path, output_path):
    """Convert MML files to LG format using an external tool, timing the process."""
    start_time = time.time()
    original_dir = os.getcwd()
    #remonte d'un niveau
    print("current path:")
    print(os.getcwd())
    
    try:
        tool_dir = os.path.join(get_project_root(), "src", "lgeval", "convert2symLG")
        os.chdir(tool_dir)
        print(os.getcwd())
        os.system(f"./mml2symlg {input_path} {output_path}")
    except Exception as e:
        print(f"Error during conversion: {e}")
        return None
    finally:
        os.chdir(original_dir)  # Return to original directory
        
    total_time = time.time() - start_time
    print(f"Time taken to convert MML to LG: {total_time:.2f} seconds")
    return total_time


# Evaluation function
def evaluate_results(path_to_mml, path_to_lg, total_time, error_file_path, report_file):
    """Evaluate conversion results, comparing directories and saving a report."""
    # Log any errors if the error file exists
    if os.path.exists(error_file_path):
        with open(error_file_path, 'r') as file:
            error_data = file.read()
            print("Error log contents:", error_data)
    else:
        print("Error file does not exist, creating it.")

    # Collect and compare lists of files in LG and MML directories
    lg_files = [f.split(".")[0] for f in os.listdir(path_to_lg)]
    mml_files = [f.split(".")[0] for f in os.listdir(path_to_mml)]

    # Generate report
    with open(report_file, 'w') as report:
        report.write("Conversion Results:\n")
        report.write(f"lg path {path_to_lg}\n")
        report.write(f"mml path {path_to_mml}\n")
        report.write(f"Conversion Time: {total_time:.2f} seconds\n")
        report.write(f"Files in LG directory: {len(lg_files)}\n")
        report.write(f"Files in MML directory: {len(mml_files)}\n")
        
        # Check for discrepancies in file counts and list missing files
        if len(lg_files) != len(mml_files):
            report.write("Mismatch in file counts between LG and MML directories.\n")
            missing_files = [f for f in mml_files if f not in lg_files]
            for missing in missing_files:
                report.write(f"Missing in LG directory: {missing}\n")

    print(f"Report saved at: {report_file}")


def initialize(mml_path, lg_path):
    # Get the project root (two levels up from this file)
    path_to_project = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    # Set up logging/reporting relative paths
    timestamp = int(time.time())
    log_dir = os.path.join(path_to_project, f"logs/latex_2_mml_{timestamp}")
    report_file = os.path.join(path_to_project, f"reports/report_mml_2_lg_{timestamp}.txt")
    error_file_path = os.path.join(path_to_project, f"logs/error_mml_2_lg_{timestamp}.txt")

    # Ensure logging directories exist
    os.makedirs(log_dir, exist_ok=True)
    os.makedirs(os.path.dirname(report_file), exist_ok=True)

    # Clear the output folder
    os.system(f"rm -rf {lg_path}/*")


    return  error_file_path, report_file


def cleanup(lg_path):
    #remove all files that are not .lg
    #and print if there are any
    for file in os.listdir(lg_path):
        if not file.endswith(".lg"):
            os.remove(os.path.join(lg_path, file))
            print(f"Removed file: {file}")


if __name__ == '__main__':
    if len(sys.argv) != 3:
        print("To convert mml2lg:           mml2lg.py mml_dir lg_dir\n")
    elif len(sys.argv) == 3:
        mml_path = sys.argv[1]
        lg_path = sys.argv[2]
        error_file_path, report_file = initialize(mml_path,lg_path)


        
        
        # Execute conversion and evaluation
        conversion_time = run_conversion(mml_path, lg_path)
        cleanup(lg_path)
        evaluate_results(mml_path, lg_path, conversion_time, error_file_path, report_file)



#%%