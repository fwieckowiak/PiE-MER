
import os
import sys

# The first argument is the path to the Bokeh folder
if __name__ == "__main__":
    path_to_bokeh = sys.argv[1]
    html_bokeh_files = [x for x in os.listdir(path_to_bokeh) if x.endswith(".html")]

    # Generate the menu HTML
    menu_items = "\n".join(
        f'<a href="{file}" class="menu-link">{file.split("_")[1]}</a>'
        for file in html_bokeh_files
    )
    menu_html = f"""
    <div class="menu" style="
        padding: 20px; 
        background-color: #1f2d3d; 
        border-radius: 8px; 
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1); 
        max-width: 100%;
    ">
        <h3 style="
            margin-top: 0; 
            color: #edf2f4; 
            font-family: Arial, sans-serif; 
            font-weight: 600;
        ">Available Plots:</h3>
        <div style="display: flex; flex-direction: row; gap: 10px; flex-wrap: wrap;">
            {menu_items}
        </div>
    </div>
    <style>
        .menu-link {{
            text-decoration: none;
            font-family: Arial, sans-serif;
            color: #8d99ae;
            padding: 10px 15px;
            background-color: #edf2f4;
            border-radius: 4px;
            transition: all 0.3s ease;
            text-align: center;
        }}
        .menu-link:hover {{
            color: #edf2f4;
            background-color: #ef233c;
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
        }}
    </style>
    """


    for file in html_bokeh_files:
        # Read the content of the file
        file_path = os.path.join(path_to_bokeh, file)
        with open(file_path, "r") as f:
            content = f.read()

        # Insert the menu after the opening <body> tag
        if "<body>" in content:
            updated_content = content.replace("<body>", f"<body>\n{menu_html}", 1)
        else:
            print(f"Warning: <body> tag not found in {file}. Skipping.")
            continue

        # Write the updated content back to the file
        with open(file_path, "w") as f:
            f.write(updated_content)

    print("Menu added to all HTML files.")
