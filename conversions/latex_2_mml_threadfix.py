import os
import sys
import glob
import time
import subprocess
import re
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor
import shutil
def pre_process_latex(latex_str):
    """Preprocess LaTeX string: remove $$, \left, \right, and \label commands."""
    latex_str = latex_str.strip('$')  # Remove any leading or trailing $$
    latex_str = latex_str.replace("\\right", "").replace("\\left", "")
    latex_str = re.sub(r'\\label{.*?}', '', latex_str)  # Remove \label commands

    #also if you find a \text{...} , replace by mbox
    latex_str = re.sub(r'\\text{(.*?)}', r'\\mbox{\1}', latex_str)
    
    return latex_str

def strip_namespace(elem):
    """Recursively remove the namespace from the tags."""
    if elem.tag.startswith('{'):
        elem.tag = elem.tag.split('}', 1)[1]
    for child in elem:
        strip_namespace(child)


import unicodedata

# Mapping tables based on Unicode specification
# Bold Latin capitals: U+1D400–U+1D419 → 'A'..'Z'
# Bold Latin lowercase: U+1D41A–U+1D433 → 'a'..'z'
# Bold digits: U+1D7CE–U+1D7D7 → '0'..'9'
# Bold Greek capitals: U+1D6A8–U+1D6C1 → U+0391–U+03A9
# Bold Greek lowercase: U+1D6C2–U+1D6DB → U+03B1–U+03C9

def remove_math_bold(char):
    cp = ord(char)

    # Latin capital
    if 0x1D400 <= cp <= 0x1D419:
        return chr(cp - 0x1D400 + ord('A'))

    # Latin lowercase
    if 0x1D41A <= cp <= 0x1D433:
        return chr(cp - 0x1D41A + ord('a'))

    # Digits
    if 0x1D7CE <= cp <= 0x1D7D7:
        return chr(cp - 0x1D7CE + ord('0'))

    # Greek capital
    if 0x1D6A8 <= cp <= 0x1D6C1:
        return chr(cp - 0x1D6A8 + 0x0391)

    # Greek lowercase
    if 0x1D6C2 <= cp <= 0x1D6DB:
        return chr(cp - 0x1D6C2 + 0x03B1)

    # Not bold mathematical → return unchanged
    return char


def strip_math_bold(text):
    return "".join(remove_math_bold(c) for c in text)



def clean_mathml(math_elem):
    """Recursively clean the MathML element."""
    allowed_attrs = ['stretchy', 'class']
    for attr in list(math_elem.attrib):
        if attr not in allowed_attrs:
            del math_elem.attrib[attr]
    for child in list(math_elem):
        clean_mathml(child)
    return math_elem
import unicodedata
import xml.etree.ElementTree as ET

def remove_math_bold(char):
    cp = ord(char)

    # Latin capitals
    if 0x1D400 <= cp <= 0x1D419:
        return chr(cp - 0x1D400 + ord('A'))

    # Latin lowercase
    if 0x1D41A <= cp <= 0x1D433:
        return chr(cp - 0x1D41A + ord('a'))

    # Greek capital
    if 0x1D6A8 <= cp <= 0x1D6C1:
        return chr(cp - 0x1D6A8 + 0x0391)

    # Greek lowercase
    if 0x1D6C2 <= cp <= 0x1D6DB:
        return chr(cp - 0x1D6C2 + 0x03B1)

    # Digits
    if 0x1D7CE <= cp <= 0x1D7D7:
        return chr(cp - 0x1D7CE + ord('0'))

    return None   # Not mathematical bold


def convert_mi_node(mi):
    """Convert <mi>𝐰</mi> into <mi mathvariant="bold">w</mi> when needed."""
    if mi.text and len(mi.text) == 1:
        normal = remove_math_bold(mi.text)
        if normal is not None:
            mi.set("mathvariant", "bold")
            mi.text = normal


def post_process_latexml_file(path_to_file):
    """Post-process the LaTeXML-generated MathML file to clean it."""
    try:
        tree = ET.parse(path_to_file)
        print(f"Processing file: {path_to_file}")
        time.sleep(1)
        root = tree.getroot()
        namespaces = {'m': 'http://www.w3.org/1998/Math/MathML'}

        math_elements = root.findall('.//m:math', namespaces)
        cleaned_mathml = []

        for math_elem in math_elements:
            strip_namespace(math_elem)
            cleaned = clean_mathml(math_elem)

            # --- NEW PART: detect and convert bold characters ---
            for mi in cleaned.findall('.//mi'):
                convert_mi_node(mi)
            # ----------------------------------------------------

            cleaned_mathml.append(ET.tostring(cleaned, encoding='unicode'))

        # Cleanup rules (unchanged)
        cleaned_mathml = [m.replace('<mo>\u2062</mo>', '') for m in cleaned_mathml]
        cleaned_mathml = [m.replace('<mstyle>', '') for m in cleaned_mathml]
        cleaned_mathml = [m.replace('</mstyle>', '') for m in cleaned_mathml]

        return '\n'.join(cleaned_mathml)

    except Exception as e:
        print(f"Error processing the file: {e}")
        return None

    

import uuid

def process_file(txt_file, output_dir, log_dir, temp_path):
    """Process a single LaTeX file and convert it to MathML."""
    # Vérification pour éviter de retraiter les fichiers déjà convertis
    if os.path.exists(os.path.join(output_dir, os.path.splitext(os.path.basename(txt_file))[0] + '.mml')):
        print('skip')
        return 'skipped', txt_file

    # Lire et pré-traiter le contenu du fichier LaTeX
    with open(txt_file, 'r') as file:
        latex_str = pre_process_latex(file.read().strip())

    # Générer un fichier temporaire unique pour chaque thread
    unique_id = str(uuid.uuid4())
    temp_tex_file = os.path.join(temp_path, f'temp_{unique_id}.tex')
    temp_mml_file = os.path.join(temp_path, f'temp_{unique_id}.mml')
    
    # Écriture du contenu LaTeX dans le fichier temporaire
    with open(temp_tex_file, 'w') as tex_file:
        tex_file.write(
            "\\documentclass{article}\n"
            # "\\usepackage{amsmath}\n"
            # "\\usepackage[T1]{fontenc}\n"
            # "\\usepackage{lmodern}\n"
            # "\\usepackage{amstext}\n"
            "\\begin{document}\n"
            "$$\n"
            f"{latex_str}\n"
            "$$\n"
            "\\end{document}\n"
        )


    # Chemins pour les fichiers de sortie et de log
    mml_file_name = os.path.splitext(os.path.basename(txt_file))[0] + '.mml'
    mml_file_path = os.path.join(output_dir, mml_file_name)

    try:
        # Appel de `latexml` avec un fichier temporaire unique
        proc = subprocess.Popen([
                'latexml',
                temp_tex_file,
                '--destination=' + temp_mml_file,
                # '--preload=amsmath.sty',
                # '--preload=amstext.sty'
                        
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            outs, errs = proc.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            outs, errs = proc.communicate()

        if proc.returncode != 0:
            print(f"Error converting {txt_file}: {errs.decode('utf-8')}")
            return 'error', txt_file

        # Conversion vers MathML avec `latexmlpost`
        subprocess.run(['latexmlpost', '--presentationmathml', temp_mml_file, '--destination=' + temp_mml_file],
                 stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL, check=True)

        # Post-traitement et sauvegarde du résultat final
        
        cleaned_output = post_process_latexml_file(temp_mml_file)
        with open(mml_file_path, 'w') as mml_file:
            if cleaned_output is not None and cleaned_output != '':
                mml_file.write(cleaned_output)
            else:
                print(f"Error processing {txt_file}: empty cleaned_output")
                return 'error', txt_file

        print(f"Converted and cleaned: {txt_file} to {mml_file_path}")
        return 'success', txt_file
    except Exception as e:
        print(f"Error processing {txt_file}: {e}")
        return 'error', txt_file
    finally:
        # Nettoyage des fichiers temporaires
        if os.path.exists(temp_tex_file):
            os.remove(temp_tex_file)
        if os.path.exists(temp_mml_file):
            os.remove(temp_mml_file)

def run_full_latex_to_mml_conv_latexml(input_dir, output_dir, log_dir, report_file, temp_path):
    """Main function to convert LaTeX to MathML using LaTeXML."""
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(log_dir, exist_ok=True)
    os.makedirs(temp_path, exist_ok=True)

    start_time = time.time()
    txt_files = glob.glob(os.path.join(input_dir, '*.txt'))

    with ProcessPoolExecutor(max_workers=os.cpu_count()) as executor:
        results = list(executor.map(
            process_file,
            txt_files,
            [output_dir] * len(txt_files),
            [log_dir] * len(txt_files),
            [temp_path] * len(txt_files)
        ))

    end_time = time.time()
    total_time = end_time - start_time

    skipped = sum(1 for result in results if result[0] == 'skipped')
    errors = [result[1] for result in results if result[0] == 'error']

    with open(report_file, 'w') as report:
        report.write('Conversion Report\n=================\n')
        report.write(f"converted from \n {input_dir} \n to {output_dir}\n")
        report.write(f"Total files processed: {len(txt_files)}\n")
        report.write(f"Total .mml files created: {len(txt_files) - skipped - len(errors)}\n")
        report.write(f"Total conversion time: {total_time:.2f} seconds\n\n")
        report.write(f"Skipped files: {skipped}\n")

        if errors:
            report.write('Errors:\n')
            for error in errors:
                report.write(f"{error}\n")
        else:
            report.write('No errors occurred during processing.\n')

    print(f'Report saved to {report_file}')

def initialize():
    main_folder_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sys.path.append(main_folder_path)

    time_report = int(time.time())
    log_dir = f"log/latex_2_mml_{time_report}"
    report_file = f"reports/report_latex_2_mml_{time_report}.txt"
    temp_path = f"temp/latex_2_mml_{time_report}"
    return log_dir, report_file, temp_path

if __name__ == '__main__':
    # if len(sys.argv) != 3:
    #     print("Usage: latex_2_mml.py tex_dir mml_dir\n")
    # else:
        input_dir = sys.argv[1]
        output_dir = sys.argv[2]
        ocr_type = sys.argv[3] if len(sys.argv) > 3 else "--tex_ocr"

        if ocr_type == "--mml_ocr":
            print("Using existing .mml files as source, skipping conversion.")
            #if it is the case, the content of the input files is already in MathML, so we just need to copy them to the output dir
            #but remove the $$ at the beginning and the end of the content
            #and change the extension to .mml
            os.makedirs(output_dir, exist_ok=True)
            for txt_file in glob.glob(os.path.join(input_dir, '*.txt')):
                with open(txt_file, 'r') as file:
                    content = file.read().strip()
                    if content.startswith('$$') and content.endswith('$$'):
                        content = content[2:-2].strip()
                    mml_file_name = os.path.splitext(os.path.basename(txt_file))[0] + '.mml'
                    mml_file_path = os.path.join(output_dir, mml_file_name)
                    with open(mml_file_path, 'w') as mml_file:
                        mml_file.write(content)
            #stop the execution
            print("Copying completed. Exiting.")
            sys.exit(0)

        log_dir, report_file, temp_path = initialize()
        #REMOVE all .log from /docs
        log_files = glob.glob(os.path.join("docs", '*.log'))
        for log_file in log_files:
            os.remove(log_file)

        run_full_latex_to_mml_conv_latexml(input_dir, output_dir, log_dir, report_file, temp_path)


        print("XXX"*20)
        #REMOVE all .log from /docs
        log_files = glob.glob(os.path.join("docs", '*.log'))
        for log_file in log_files:
            os.remove(log_file)

        #remove th folder 
        shutil.rmtree("temp")

        #in the root, remove any file starting with temp_ and ending with .latexml.log
        for file in os.listdir("."):
            if file.startswith("temp_") and file.endswith(".latexml.log"):
                os.remove(file)
            if file.startswith("temp_") and file.endswith(".latexmlpost.log"):
                os.remove(file)
