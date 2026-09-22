import os
import sys

# Paths passed from the shell script
path_to_GT_tex = sys.argv[1]
path_to_GT_mml = sys.argv[2]

# Ensure the tex folder exists
if not os.path.exists(path_to_GT_tex):
    os.makedirs(path_to_GT_tex)
    print(f"Created folder: {path_to_GT_tex}")
else:
    print(f"Folder {path_to_GT_tex} already exists.")

# Iterate over the .mml files in path_to_GT_mml
for mml_file in os.listdir(path_to_GT_mml):
    if mml_file.endswith('.mml'):
        # Corresponding .txt file
        txt_file = os.path.splitext(mml_file)[0] + '.txt'
        txt_file_path = os.path.join(path_to_GT_tex, txt_file)
        
        # Create the .txt file with the content $$ 1 $$
        with open(txt_file_path, 'w') as f:
            f.write('$$ 1 $$')
    print(f"Created placeholder files")
