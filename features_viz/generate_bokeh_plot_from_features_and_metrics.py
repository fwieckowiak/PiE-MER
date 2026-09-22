import argparse
# %% this code is to generate a bokeh plot
# i want to make it interactive
# i want to import df_dither, and plot each row of the dataset on a 2d plot
# on the x axis and y axis have dropdowns to select the column to plot
# when i hover a point, i want to show the image
# i will save the image in a folder and display it in a bokeh plot

from datetime import datetime
import re
import pandas as pd
import numpy as np
from bokeh.plotting import figure, output_file, show
from bokeh.models import ColumnDataSource, HoverTool, CategoricalColorMapper
from bokeh.palettes import Spectral6
from bokeh.io import output_file, show
from bokeh.models import CustomJS, Select, Button, Checkbox
from bokeh.plotting import figure, output_file, show, save
from bokeh.models import ColumnDataSource, HoverTool, LegendItem, Legend, Slider, Div
from bokeh.io import output_notebook
from bokeh.layouts import row, column
from datasets import load_from_disk
import sys
import os
from PIL import Image
import random
import json
import shutil


def json_to_html(data):
    """
    Converts a nested JSON object to an HTML string.
    :param data: dict, JSON object to be converted.
    :return: str, HTML string representation.
    """
    def generate_html(obj, level=1): 
        html = ""
        if isinstance(obj, dict):
            for key, value in obj.items():
                # Use <h1>, <h2>, ..., based on the nesting level
                html += f"<h{level}>{key.replace('_', ' ').title()}</h{level}>\n"
                html += generate_html(value, level + 1)
        elif isinstance(obj, list):
            for item in obj:
                html += generate_html(item, level)
        else:
            # Format the leaf values
            html += f"<b>{obj}</b><br>\n"
        return html

    html_content = generate_html(data)
    return f"<html><body>{html_content}</body></html>"


def save_images_raw_for_display(L_name_img_pairs, path_to_save, folder_name_bokeh="images_for_bokeh"):
    # Create the folder "images_for_bokeh" if it doesn't exist
    output_dir = os.path.join(path_to_save, folder_name_bokeh)
    os.makedirs(output_dir, exist_ok=True)
    print("the output dir is ", output_dir)

    L_already_in_file = os.listdir(output_dir)
    # Check if all images are already in the folder
    image_names_in_pairs = set(
        image_name for image_name, _ in L_name_img_pairs)
    images_not_in_file = image_names_in_pairs.difference(L_already_in_file)

    # Only proceed if there are images not already in the folder
    if not images_not_in_file:
        print("All images are already in the folder.")
        return
    else:
        print(f"Images not in the folder: {images_not_in_file}")
        # erase the oflder and recreate it
        for f in os.listdir(output_dir):
            os.remove(os.path.join(output_dir, f))

    # Save images as PNG
    for i in range(len(L_name_img_pairs)):

        image_name, image_data = L_name_img_pairs[i]
        L_name_img_pairs[i][1]
        image_path = os.path.join(output_dir, f"{image_name}")
        #replace .tif with .png
        image_path = re.sub(r'\.tif$', '.png', image_path)
        print("saving image to ", image_path)

        if not os.path.exists(image_path):
            image_data.save(image_path, format="PNG")


def add_display_size_ori(df_csv, reduce_factor=0.3,reduce_factor_pred=0.3):
    # add two col, img_h_dis and img_w_dis
    # which are the shape of the image

    df_csv['img_h_dis'] = df_csv['img_path_bokeh'].apply(
        lambda x: int(reduce_factor*Image.open(x).size[1]))
    df_csv['img_w_dis'] = df_csv['img_path_bokeh'].apply(
        lambda x: int(reduce_factor*Image.open(x).size[0]))
    
    
    
    df_csv['pred_img_h_dis'] = df_csv['pred_img_path_bokeh'].apply(
        lambda x: int(reduce_factor_pred * Image.open(x).size[1]) if os.path.exists(x) else 0
    )
    df_csv['pred_img_w_dis'] = df_csv['pred_img_path_bokeh'].apply(
        lambda x: int(reduce_factor_pred * Image.open(x).size[0]) if os.path.exists(x) else 0
    )

def add_display_size(df_csv, reduce_factor=0.3, reduce_factor_pred=0.3):
    # Add two columns: img_h_dis and img_w_dis for original image dimensions
    df_csv['img_h_dis'] = df_csv['img_path_bokeh'].apply(
        lambda x: int(reduce_factor * Image.open(x).size[1])
    )
    df_csv['img_w_dis'] = df_csv['img_path_bokeh'].apply(
        lambda x: int(reduce_factor * Image.open(x).size[0])
    )

    # Add two columns: pred_img_h_dis and pred_img_w_dis for predicted image dimensions
    def calculate_pred_size(row):
        try:
            pred_path = row['pred_img_path_bokeh']
            if os.path.exists(pred_path):
                with Image.open(pred_path) as img:
                    pred_width, pred_height = img.size
                    original_width = row['img_w_dis']

                    # Keep aspect ratio for pred image
                    scale_factor = original_width / pred_width
                    adjusted_height = int(pred_height * scale_factor)

                    return adjusted_height, original_width
            else:
                print("no image found")
                return 0, 0
        except Exception as e:
            print(f"Error calculating dimensions for {row['file_name']}: {e}")
            return 0, 0
    
    print("Calculating predicted image display sizes...")
    print(len(df_csv))

    df_csv[['pred_img_h_dis', 'pred_img_w_dis']] = df_csv.apply(
        lambda row: calculate_pred_size(row), axis=1, result_type='expand'
    )

    return df_csv

from pathlib import Path
def generate_bokeh_plot_from_features(df_csv, save_path, feature_doc, model_name,reduce_factor=0.3,reduce_factor_pred=0.3):
    """Main function to generate a Bokeh plot from features."""
    cur_time = datetime.now().strftime("%Y%m%d%H%M%S")
    save_path_html = os.path.join(save_path, f"{cur_time}_{model_name}_bokeh_plot.html")
    clean_html_files(save_path,model_name)

    output_notebook()

    output_file(filename=save_path_html)

    add_display_size(df_csv, reduce_factor,reduce_factor_pred)
    prepare_dataframe_for_plot(df_csv)

    source = ColumnDataSource(df_csv)
    plot_title = Path(path_to_pred_files.split('/')[-1]).stem
    plot = create_figure_color(source,plot_title)
    dropdown_widgets = create_dropdown_widgets(df_csv, plot, source)

    # display the whole content of features_doc in a div
    features_doc_div = Div(text=json_to_html(feature_doc), width=300)

    # Add a button to toggle the visibility of the features_doc div

    configure_hover_tools(plot)

    plot.add_tools("tap")
    # ColumnDataSource for image URLs
    image_source = ColumnDataSource(
        data=dict(url=["https://via.placeholder.com/400"], w=[1], h=[1]))

    # Create initial Div for image display
    image_plot = Div(
    text='<img src="https://via.placeholder.com/400" width="400" height="200" />', width=800)

    callback_image = CustomJS(args=dict(source=source, image_div=image_plot), code="""
    var indices = cb_obj.indices;  // Get the indices of selected points
    if (indices.length > 0) {
        var data = source.data;
        var path_to_image = data['local_img_path'][indices[0]];
        var img_width = data['img_w_dis'][indices[0]] * 5;  // Multiply width by 5
        var img_height = data['img_h_dis'][indices[0]] * 5; // Multiply height by 5

        // Update the Div's HTML content with styled Ground Truth Image
        image_div.text = `
            <div style="text-align: center; font-family: Arial, sans-serif; font-size: 16px;">
                <hr style="border: 1px solid #ccc; margin-bottom: 10px;">
                <p style="margin: 0; font-weight: bold; text-decoration: underline; font-size: 18px;">Ground Truth Image:</p>
                <img src="${path_to_image}" width="${img_width}" height="${img_height}" style="margin: 10px 0; border: 2px solid green;">
                <hr style="border: 1px solid #ccc; margin-top: 10px;">
            </div>
        `;
    }
    """)

    # Create initial Div for prediction image display
    pred_image_plot = Div(
        text='<img src="https://via.placeholder.com/400" width="400" height="200" />', width=800)

    callback_pred_image = CustomJS(args=dict(source=source, pred_image_div=pred_image_plot), code="""
    var indices = cb_obj.indices;  // Get the indices of selected points
    if (indices.length > 0) {
        var data = source.data;
        var pred_path_to_image = data['pred_local_img_path'][indices[0]];
        var pred_img_width = data['pred_img_w_dis'][indices[0]] * 5;  // Multiply width by 5
        var pred_img_height = data['pred_img_h_dis'][indices[0]] * 5; // Multiply height by 5

        // Update the Div's HTML content with styled Prediction Image
        pred_image_div.text = `
            <div style="text-align: center; font-family: Arial, sans-serif; font-size: 16px;">
                <hr style="border: 1px solid #ccc; margin-bottom: 10px;">
                <p style="margin: 0; font-weight: bold; text-decoration: underline; font-size: 18px;">Prediction Image:</p>
                <img src="${pred_path_to_image}" width="${pred_img_width}" height="${pred_img_height}" style="margin: 10px 0; border: 2px solid red;">
                <hr style="border: 1px solid #ccc; margin-top: 10px;">
            </div>
        `;
    }
    """)


    source.selected.js_on_change('indices', callback_image)
    
    source.selected.js_on_change('indices', callback_pred_image)
    # Separate callbacks and Divs for LaTeX and MathML based on data columns
    if 'pred_latex' in df_csv.columns:
        latex_display = Div(text='', width=800)
        latex_callback = CustomJS(args=dict(source=source, latex_div=latex_display), code="""
                var indices = cb_obj.indices;
                if (indices.length > 0) {
                    var data = source.data;
                    var idx = indices[0];

                    // Check if columns exist
                    var latex_text = (data.hasOwnProperty('latex_string') && data['latex_string'][idx]) ? data['latex_string'][idx] : "";
                    var pred_latex_text = (data.hasOwnProperty('pred_latex') && data['pred_latex'][idx]) ? data['pred_latex'][idx] : "";

                    // Escape HTML special characters
                    latex_text = latex_text.replace(/</g, "&lt;").replace(/>/g, "&gt;");
                    pred_latex_text = pred_latex_text.replace(/</g, "&lt;").replace(/>/g, "&gt;");

                    latex_div.text = `
                    <div style="text-align: center; font-family: Arial, sans-serif; font-size: 16px;">
                        <hr style="border: 1px solid #ccc; margin-bottom: 10px;">
                        <p style="margin: 0; font-weight: bold; text-decoration: underline; font-size: 18px;">Ground Truth:</p>
                        <p style="margin: 5px 0; color: green; font-size: 16px; font-style: italic;">${latex_text}</p>
                        <hr style="border: 1px solid #ccc; margin-top: 10px; margin-bottom: 10px;">
                        <p style="margin: 0; font-weight: bold; text-decoration: underline; font-size: 18px;">Prediction:</p>
                        <p style="margin: 5px 0; color: red; font-size: 16px; font-style: italic;">${pred_latex_text}</p>
                        <hr style="border: 1px solid #ccc; margin-top: 10px;">
                    </div>
                    `;
                }
            """)


        source.selected.js_on_change('indices', latex_callback)
    else:
        latex_display = None
        print("latex not happy")
    if 'mml_string' in df_csv.columns:
        mathml_display = Div(text='', width=800)
        mathml_callback = CustomJS(args=dict(source=source, mathml_div=mathml_display), code="""
            var indices = cb_obj.indices;
            if (indices.length > 0) {
                var data = source.data;
                var mml_text = data['mml_string'][indices[0]];
                var cleaned_mml_text = data['gt_mml_cleaned'][indices[0]];
                var pred_cleaned_mml_text = data['pred_mml_cleaned'][indices[0]];
                var pred_mml_text = data['pred_mml'][indices[0]];

                mathml_div.text = `
                    <div style="text-align: center; font-family: Arial, sans-serif; font-size: 16px;">
                        <hr style="border: 1px solid #ccc; margin-bottom: 10px;">
                        <p style="margin: 0; font-weight: bold; text-decoration: underline; font-size: 18px;">Ground Truth MathML:</p>
                        <pre style="margin: 5px 0; font-size: 26px; font-family: monospace; color: green; background-color: #f9f9f9; padding: 10px; border-radius: 5px; overflow-x: auto;">${mml_text}</pre>
                        <textarea style="width: 800px; height: 200px; font-size: 16px; font-family: monospace; background-color: #f5f5f5; margin-top: 10px; border: 1px solid #ddd; border-radius: 5px;" readonly>${mml_text}</textarea>

                        <hr style="border: 1px solid #ccc; margin-bottom: 10px;">
                        <p style="margin: 0; font-weight: bold; text-decoration: underline; font-size: 18px;">Cleaned Ground Truth MathML:</p>
                        <pre style="margin: 5px 0; font-size: 26px; font-family: monospace; color: green; background-color: #f9f9f9; padding: 10px; border-radius: 5px; overflow-x: auto;">${cleaned_mml_text}</pre>
                        <textarea style="width: 800px; height: 200px; font-size: 16px; font-family: monospace; background-color: #f5f5f5; margin-top: 10px; border: 1px solid #ddd; border-radius: 5px;" readonly>${cleaned_mml_text}</textarea>


                        <hr style="border: 1px solid #ccc; margin-top: 20px; margin-bottom: 10px;">
                        <p style="margin: 0; font-weight: bold; text-decoration: underline; font-size: 18px;">Prediction MathML:</p>
                        <pre style="margin: 5px 0; font-size: 26px; font-family: monospace; color: red; background-color: #f9f9f9; padding: 10px; border-radius: 5px; overflow-x: auto;">${pred_mml_text}</pre>
                        <textarea style="width: 800px; height: 200px; font-size: 16px; font-family: monospace; background-color: #f5f5f5; margin-top: 10px; border: 1px solid #ddd; border-radius: 5px;" readonly>${pred_mml_text}</textarea>

                        <hr style="border: 1px solid #ccc; margin-top: 20px; margin-bottom: 10px;">
                        <p style="margin: 0; font-weight: bold; text-decoration: underline; font-size: 18px;">Prediction Cleaned MathML:</p>
                        <pre style="margin: 5px 0; font-size: 26px; font-family: monospace; color: blue; background-color: #f0f8ff; padding: 10px; border-radius: 5px; overflow-x: auto;">${pred_cleaned_mml_text}</pre>
                        <textarea style="width: 800px; height: 200px; font-size: 16px; font-family: monospace; background-color: #eef; margin-top: 10px; border: 1px solid #ddd; border-radius: 5px;" readonly>${pred_cleaned_mml_text}</textarea>

                        <hr style="border: 1px solid #ccc; margin-top: 20px;">
                    </div>
                `;
            }
        """)

        source.selected.js_on_change('indices', mathml_callback)
    else:
        mathml_display = None
        #input("mml not happy")
    # Arrange layout conditionally
    layout_elements = [image_plot,pred_image_plot]
    if latex_display:
        layout_elements.append(latex_display)
    if mathml_display:
        layout_elements.append(mathml_display)

    layout_display_dataset = column(*layout_elements)

    print(len(layout_elements))
    print(df_csv.columns)

    select_y_axis, select_x_axis = dropdown_widgets
    layout = row(column(row(select_y_axis, plot), select_x_axis,
                 layout_display_dataset), features_doc_div)

    features_doc_div

    #finally, i want to print in the bokeh plot as text the mean values for each metric
        # file_names = source.data['file_name']
        # 'red' if 'embed' in file_name
        # else 'yellow' if 'isolated' in file_name
        # else 'blue'
        # for file_name in file_names
    file_names = source.data['file_name']
    colors = [
        'red' if 'embed' in file_name
        else 'yellow' if 'isolated' in file_name
        else 'blue'
        for file_name in file_names
    ]
    df_csv_only_numbers = df_csv.select_dtypes(include=[np.number, np.int64, np.float64])

    #add colour column
    df_csv_only_numbers['color'] = colors

    #now group by color and calculate mean for each metric
    metrics_red = df_csv_only_numbers[df_csv_only_numbers['color'] == 'red'].drop(columns=['color'])
    metrics_yellow = df_csv_only_numbers[df_csv_only_numbers['color'] == 'yellow'].drop(columns=['color'])
    metrics_blue = df_csv_only_numbers[df_csv_only_numbers['color'] == 'blue'].drop(columns=['color'])


    metrics_red_mean = metrics_red.mean()
    metrics_yellow_mean = metrics_yellow.mean()
    metrics_blue_mean = metrics_blue.mean()
    
    print(metrics_red_mean)
    print(metrics_yellow_mean)
    print(metrics_blue_mean)

    #print in the bokeh plot as text the mean values for each metric
    metrics_red_mean_str = ",\n ".join([f"{key}: {value:.2f}" for key, value in metrics_red_mean.items()])
    metrics_yellow_mean_str = ",\n ".join([f"{key}: {value:.2f}" for key, value in metrics_yellow_mean.items()])
    metrics_blue_mean_str = ",\n ".join([f"{key}: {value:.2f}" for key, value in metrics_blue_mean.items()])
    
    #now use these str to print in the bokeh plot as text the mean values for each metric
    #use the bokeh div
    features_doc_div.text = f"Metrics for red: {metrics_red_mean_str}<br>Metrics for yellow: {metrics_yellow_mean_str}<br>Metrics for blue: {metrics_blue_mean_str}"

    #add it to layout
    layout = row(column(row(select_y_axis, plot), select_x_axis,
                 layout_display_dataset), features_doc_div)

    display_plot(layout, save_path_html)
    
    return df_csv


def clean_html_files(save_path,model_name):
    """Remove existing HTML files in the folder."""
    for file in os.listdir(save_path):
        if file.endswith(".html") and model_name in file:
            os.remove(os.path.join(save_path, file))


def prepare_dataframe_for_plot(df_csv):
    """Prepare the dataframe by adding necessary columns."""
    df_csv['y_axis'] = 0
    df_csv['x_axis'] = 0


def create_figure(source,my_title = "awesome plot"):
    """Create and configure the Bokeh figure."""
    p = figure(title=my_title,
               x_axis_label="x_axis", y_axis_label="y_axis",
               x_axis_type="linear", y_axis_type="linear",
               width=1000, height=600)
    p.scatter(x='x_axis', y='y_axis', line_color=None, size=10, source=source)
    return p

def create_figure_color(source, my_title="awesome plot"):
    """Create and configure the Bokeh figure."""
    # Add a 'color' column to the data source based on the 'file_name' logic
    file_names = source.data['file_name']
    colors = [
        'red' if 'embed' in file_name
        else 'yellow' if 'isolated' in file_name
        else 'blue'
        for file_name in file_names
    ]
    source.data['color'] = colors

    # Create the figure
    p = figure(title=my_title,
               x_axis_label="x_axis", y_axis_label="y_axis",
               x_axis_type="linear", y_axis_type="linear",
               width=1000, height=600)
    
    # Use the 'color' column for the scatter glyph
    p.scatter(x='x_axis', y='y_axis', color='color', line_color=None, size=10, source=source)
    return p


def create_dropdown_widgets(df_csv, plot, source):
    """Create dropdown widgets for axis selection."""
    dropdown_options = [
        col for col in df_csv.columns if
        df_csv[col].dtype == 'int64'
        or df_csv[col].dtype == 'float64'
    ]
    
    limited_dropdown_options = [
    "feature_image_ratio",
    "feature_latex_len_raw_eq",
    "feature_latex_len_tokenized_eq",
    "img_h_dis",
    "img_w_dis",
    "metric_lateximage_exact_match",
    "metric_lateximage_exact_match_ignore_whitespace",
    "metric_lateximage_levenshtein_distance_normalized",
    "metric_lateximage_pixel_difference",
    "metric_lateximage_pixel_difference_normalized",
    "metric_lateximage_missing_from_pred",

    "metric_mmlimage_exact_match",
    "metric_mmlimage_exact_match_ignore_whitespace",
    "metric_mmlimage_levenshtein_distance_normalized",
    "metric_mmlimage_pixel_difference",
    "metric_mmlimage_pixel_difference_normalized",

    "metric_mmlimage_new_pixel_difference_normalized",
    "metric_mmlimage_new_pixel_difference_histo_normalized",
    "metric_mmlimage_new_levenshtein_distance_normalized",
    "metric_mmlimage_new_exact_match",

    "metric_mmlimage_missing_from_pred",
    "metric_latex_exact_match_char",
    "metric_latex_exact_match_char_ws",
    "metric_latex_levenshtein_char",
    "metric_latex_levenshtein_token",
    "metric_latex_levenshtein_char_normalized",
    "metric_latex_levenshtein_token_normalized",
    "metric_latex_missing_from_pred",
    "metric_lg_D_B",
    "metric_lg_D_C",
    "metric_lg_D_L",
    "metric_lg_D_R",
    "metric_lg_D_E(%)",
    "metric_lg_hasCorrectSegLab",
    "metric_lg_hasCorrectStructure",
    "metric_lg_hasCorrectSegments",
    "metric_lg_hasCorrectRelationLocations",
    "metric_lg_hasCorrectRelLab",

    "metric_mml_exact_match_char",
    "metric_mml_exact_match_token",
    "metric_mml_levenshtein_char_normalized",
    "metric_mml_levenshtein_token_normalized",
    "metric_mml_missing_from_pred",
    "metric_mml_structural_similarity",
    "metric_mml_tree_edit_distance_normalized",

    "metric_cleanedmml_levenshtein_token_nomrow_normalized",
    "metric_cleanedmml_exact_match_char",
    "metric_cleanedmml_exact_match_token",
    "metric_cleanedmml_levenshtein_char_normalized",
    "metric_cleanedmml_levenshtein_token_normalized",
    "metric_cleanedmml_missing_from_pred",
    "metric_cleanedmml_structural_similarity",
    "metric_cleanedmml_tree_edit_distance_normalized",



    "pred_img_h_dis",
    "pred_img_w_dis",
    "x_axis",
    "y_axis"
]

    
    
    dropdown_options = sorted(limited_dropdown_options)

    select_y_axis = Select(title="y_axis", value="y_axis",
                           options=limited_dropdown_options)
    select_x_axis = Select(title="x_axis", value="x_axis",
                           options=limited_dropdown_options)

    setup_callbacks(select_y_axis, select_x_axis, plot, source)
    return select_y_axis, select_x_axis


def setup_callbacks(select_y_axis, select_x_axis, plot, source):
    """Set up JavaScript callbacks for dropdown widgets."""
    callback_for_y = CustomJS(args=dict(source=source, p=plot, yaxis=plot.yaxis[0]), code="""
        var data = source.data;
        var y_column = cb_obj.value;
        data['y_axis'] = data[y_column];
        source.change.emit();
        yaxis.axis_label = y_column;
    """)

    callback_for_x = CustomJS(args=dict(source=source, p=plot, xaxis=plot.xaxis[0]), code="""
        var data = source.data;
        var x_column = cb_obj.value;
        data['x_axis'] = data[x_column];
        source.change.emit();
        xaxis.axis_label = x_column;
    """)

    select_y_axis.js_on_change('value', callback_for_y)
    select_x_axis.js_on_change('value', callback_for_x)


def configure_hover_tools(plot):
    """Add hover tools to the plot."""
    hover_pure_img = HoverTool(tooltips="""
        <div>-------------------------
            <div>My image "@local_img_path" <br>
                <img
                    src="@local_img_path"  alt="@img"  height ="@img_h_dis" width = "@img_w_dis"
                    style="float: left; margin: 0px 15px 15px 0px;"
                    border="2"
                ></img>
                x: @x_axis<br>
                y: @y_axis<br>
                -------------------------
            </div>
        </div>
    """, attachment='left')

    plot.add_tools(hover_pure_img)


def display_plot(layout, save_path_html):
    """Display and save the plot layout."""
    show(layout)
    save(layout, filename=save_path_html)


def load_and_validate_data(path_to_csvs, path_to_HF_dataset):
    """Load CSV and Hugging Face dataset and validate lengths."""
    df_csv = pd.DataFrame()
    
    #make sure that the first path in path_to_csvs has "features_metrics-latex" in it
    for i, path in enumerate(path_to_csvs):
        if "features_metrics-latex" in path:
            # Move it to the first position
            path_to_csvs.insert(0, path_to_csvs.pop(i))
            break

    for path in path_to_csvs:
        if not os.path.exists(path):
            raise FileNotFoundError(f"File not found: {path}")

        # Read the CSV file into a DataFrame
        df_i = pd.read_csv(path)

        # if there is a col image_name
        # rename it file_name
        if 'image_name' in df_i.columns:
            df_i.rename(columns={'image_name': 'file_name'}, inplace=True)
        # add a col "base_name" 
        df_i['base_name'] = df_i['file_name'].apply(
            lambda x: Path(x).stem)
        df_i['base_name'] =df_i['base_name'].apply(lambda x: x.replace("_basic",""))

        if "100009e256" in df_i['base_name'].values:
            print(path)
            ##input()
        # Ensure 'file_name' exists in the DataFrame
        if 'file_name' not in df_i.columns:
            raise KeyError(f"'file_name' column not found in {path}")

        # Merge with the existing DataFrame, joining on 'file_name' and dropping duplicate columns
        if df_csv.empty:
            df_csv = df_i
        else:
            df_csv = pd.merge(df_csv, df_i, how='outer',
                              on="base_name", suffixes=('', '_dup'))

            # Drop columns that are duplicates (keeping only the first occurrence)
            columns_to_drop = [
                col for col in df_csv.columns if col.endswith('_dup')]
            df_csv = df_csv.drop(columns=columns_to_drop)
       
    HF_dataset = load_from_disk(path_to_HF_dataset)['test']
    
    len_df = len(df_csv)
    len_HF = len(HF_dataset)

    if len_df != len_HF:
        #save df_csv to see the issue
        df_csv.to_csv("df_csv_error.csv")
        print("WARNING: len_df != len_HF")
        print(f"len_df: {len_df}")
        print(f"len_HF: {len_HF}")
        #the two datasets have different lengths
        #i want to print the "file_name" column of df_csv that is not in HF_dataset
        #i want to print the "img_name" column of HF_dataset that is not in df_csv
        L_file_name_df_csv = list(set(df_csv['file_name']))
        L_img_name_HF_dataset = list(set(HF_dataset['img_name']))

        print(f"len(L_file_name_df_csv): {len(L_file_name_df_csv)}")
        print(f"len(L_img_name_HF_dataset): {len(L_img_name_HF_dataset)}")

        #remove extensions
                
        L_file_name_df_csv = [Path(x).stem for x in L_file_name_df_csv]
        L_img_name_HF_dataset = [Path(x).stem for x in L_img_name_HF_dataset]

        #remove "_basic" from the filenames
        L_file_name_df_csv = [x.replace("_basic","") for x in L_file_name_df_csv]
        L_img_name_HF_dataset = [x.replace("_basic","") for x in L_img_name_HF_dataset]
        print(f"len(L_file_name_df_csv): {len(L_file_name_df_csv)}")
        print(f"len(L_img_name_HF_dataset): {len(L_img_name_HF_dataset)}")
        print(f"len(L_file_name_df_csv - L_img_name_HF_dataset): {len(L_file_name_df_csv - L_img_name_HF_dataset)}")
        print(f"len(L_img_name_HF_dataset - L_file_name_df_csv): {len(L_img_name_HF_dataset - L_file_name_df_csv)}")
        #print the files missing:
        print(f"files missing in df_csv: {set(L_img_name_HF_dataset) - set(L_file_name_df_csv)}")
        print(f"files missing in HF_dataset: {set(L_file_name_df_csv) - set(L_img_name_HF_dataset)}")
    #finally, remove any extension that df_csv['file_name'] may have
    print(df_csv.head())
    try:
        df_csv['file_name'] = df_csv['file_name'].apply(
            lambda x: Path(x).stem + ".png")
    except Exception as e:
        print(  e)
        print("WARNING: could not remove extension from df_csv['file_name']")
        #print the rows that are not of type str
        print(df_csv[df_csv['file_name'].apply(lambda x: not isinstance(x, str))])
        #print the rows that are not of type str
        #save df_csv as it is to cehck for errors :
        df_csv.to_csv("df_csv.csv")


    return df_csv, HF_dataset


def filter_filenames(csv_filenames, HF_filenames, keep_ratio):
    """Filter filenames based on the keep ratio and intersection with HF dataset."""
    csv_filenames = [Path(filename).stem for filename in csv_filenames]
    HF_filenames_set = set([Path(filename).stem for filename in HF_filenames])
    print("dank")
    print(csv_filenames[:10])
    print(HF_filenames_set)
    np.random.seed(42)  # Ensure reproducibility
    selected_filenames = np.random.choice(csv_filenames, size=int(
        len(csv_filenames) * keep_ratio), replace=False)

    # Keep only filenames that exist in HF_filenames_set
    filtered_filenames = [
        filename for filename in selected_filenames if filename in HF_filenames_set]
    return filtered_filenames


def filter_datasets(df_csv, HF_dataset, csv_filenames_filter):
    """Filter the CSV and HF dataset based on selected filenames."""
    csv_imagenames_filter = [Path(x).stem for x in csv_filenames_filter]
    print("bonjour")
    print(csv_imagenames_filter[:10])
    print(len(csv_imagenames_filter))
    print(df_csv.head())
    # Filter CSV
    df_csv = df_csv[df_csv['file_name'].str.extract(
        r'([^/]+)\.')[0].isin(csv_filenames_filter)]


        #so the difference is that the HF_dataset has .tif and the df_csv has .png
        #so we need to remove the extension from the HF_dataset img_name

    # Filter HF dataset without the extension
    images_filtered = [
        [item['img_name'], item['image']]
        for item in HF_dataset if Path(item['img_name']).stem in csv_imagenames_filter
    ]
    
    return df_csv, images_filtered


def save_images_and_update_csv(df_csv, images_filtered, save_path, folder_name_bokeh):
    """Save images and update CSV with paths for visualization."""
    save_images_raw_for_display(
        images_filtered, path_to_save=save_path, folder_name_bokeh=folder_name_bokeh)

    raw_img_names = df_csv['file_name'].apply(
        lambda x: Path(x).stem)
    df_csv['img_path_bokeh'] = [os.path.join(
        save_path, folder_name_bokeh, f"{x}.png") for x in raw_img_names]
    df_csv['local_img_path'] = [os.path.join(
        folder_name_bokeh, f"{x}.png") for x in raw_img_names]

    return df_csv


def add_latex_strings(df_csv, HF_dataset, csv_filenames_filter):
    """
    Add a 'latex_string' column to df_csv by matching the file_name column with the keys in latex_filtered.

    Parameters:
        df_csv (pd.DataFrame): DataFrame containing a 'file_name' column with paths to files.
        latex_filtered (dict): Dictionary with image names as keys and LaTeX strings as values.

    Returns:
        pd.DataFrame: Updated DataFrame with a new 'latex_string' column.
    """

    csv_imagenames_filter = [x + ".png" for x in csv_filenames_filter]

    latex_filtered = {
        Path(item['img_name']).stem: item['latex']
        for item in HF_dataset if item['img_name'] in csv_imagenames_filter
    }
    # Extract the base name (without extension) from the 'file_name' column
    df_csv['base_name'] = df_csv['file_name'].apply(
        lambda x: Path(x).stem)

    # Map the LaTeX strings to the new 'latex_string' column using the 'base_name'
    df_csv['latex_string'] = df_csv['base_name'].map(latex_filtered)

    # Drop the temporary 'base_name' column
    df_csv.drop(columns=['base_name'], inplace=True)

    return df_csv

def add_mml_strings(df_csv, HF_dataset, csv_filenames_filter):

    csv_imagenames_filter = [x + ".png" for x in csv_filenames_filter]

    mml_filtered = {
        Path(item['img_name']).stem: item['mml']
        for item in HF_dataset if item['img_name'] in csv_imagenames_filter
    }
    # Extract the base name (without extension) from the 'file_name' column
    df_csv['base_name'] = df_csv['file_name'].apply(
        lambda x: Path(x).stem)

    # Map the mml strings to the new 'mml_string' column using the 'base_name'
    df_csv['mml_string'] = df_csv['base_name'].map(mml_filtered)

    # Drop the temporary 'base_name' column
    df_csv.drop(columns=['base_name'], inplace=True)

    return df_csv

def add_pred_mml_cleaned_strings(df_csv, path_to_cleaned_files_mml):
    print(path_to_cleaned_files_mml)
    #input("cleaned path")
    predictions_content = {}
    for file in os.listdir(path_to_cleaned_files_mml):
        path_to_pred = os.path.join(path_to_cleaned_files_mml, file)
        with open(path_to_pred, 'r') as f:
            name_as_png = Path(file).stem + ".png"

            content = f.read()
            # strip starting and ending $$
            predictions_content[name_as_png] = content

    df_csv['pred_mml_cleaned'] = df_csv['file_name'].map(predictions_content)

    return df_csv



def add_cleaned_gt_mml(df_csv, path_to_gt_cleaned_mml):
    print(path_to_gt_cleaned_mml)
    #input("cleaned gt path")
    predictions_content = {}
    for file in os.listdir(path_to_gt_cleaned_mml):
        path_to_pred = os.path.join(path_to_gt_cleaned_mml, file)
        with open(path_to_pred, 'r') as f:
            name_as_png = Path(file).stem + ".png"

            content = f.read()
            # strip starting and ending $$
            predictions_content[name_as_png] = content

    df_csv['gt_mml_cleaned'] = df_csv['file_name'].map(predictions_content)

    return df_csv

def add_pred_latex(df_csv, path_to_pred_files):
    predictions_content = {}
    print(path_to_pred_files)
    for file in os.listdir(path_to_pred_files):
        path_to_pred = os.path.join(path_to_pred_files, file)
        with open(path_to_pred, 'r') as f:
            name_as_png = Path(file).stem + ".png"

            content = f.read()
            # strip starting and ending $$
            content = content.strip("$$")  # Remove $$ from the content
            predictions_content[name_as_png] = content

    df_csv['pred_latex'] = df_csv['file_name'].map(predictions_content)

    return df_csv


def add_pred_mml(df_csv, path_to_pred_files_mml):
    predictions_content = {}
    for file in os.listdir(path_to_pred_files_mml):
        path_to_pred = os.path.join(path_to_pred_files_mml, file)
        with open(path_to_pred, 'r') as f:
            name_as_png = Path(file).stem + ".png"

            content = f.read()
            # strip starting and ending $$
            predictions_content[name_as_png] = content

    df_csv['pred_mml'] = df_csv['file_name'].map(predictions_content)

    return df_csv


def save_pred_images_from_folder(path_to_pred_images, L_name_pred_img, path_to_save, folder_name_bokeh_for_pred,model_name):
    # Create the folder "images_for_bokeh" if it doesn't exist
    

    output_dir = os.path.join(path_to_save, folder_name_bokeh_for_pred)
    os.makedirs(output_dir, exist_ok=True)

    L_already_in_file = os.listdir(output_dir)
    # only keep the file with "pred" in them

    # Check if all images are already in the folder
    
    print(path_to_pred_images)
    #input("3")
    images_not_in_file = set(L_name_pred_img).difference(set(L_already_in_file))

    # Only proceed if there are images not already in the folder
    if not images_not_in_file:
        print("All pred images are already in the folder.")
        return
    else:
        print(f"Images not in the pred folder: {images_not_in_file}")
        # erase the oflder and recreate it
        for f in os.listdir(output_dir):
            os.remove(os.path.join(output_dir, f))

    # Save images as PNG
    for i in range(len(L_name_pred_img)):

        image_full_path = os.path.join(path_to_pred_images, L_name_pred_img[i].replace("_basic","")+"_basic.png")
        print(image_full_path)
        print(path_to_pred_images)
        #input()
        image_save_path = os.path.join(
            output_dir, f"{L_name_pred_img[i]}_"+model_name+".png")
        try:
            if not os.path.exists(image_save_path):
                # copy the image to the folder
                shutil.copy(image_full_path, image_save_path)
        except Exception as e:
            print(f"Error copying image {image_full_path} to {image_save_path}: {e}")

def save_pred_images_and_update_csv(df_csv, path_to_pred_images, images_filtered, save_path, folder_name_bokeh,model_name):
    """Save images and update CSV with paths for visualization."""
    
    L_name_pred_img = [Path(item[0]).stem for item in images_filtered]

    
    print(path_to_pred_images)
    #input("2")
    
    
    folder_name_bokeh_for_pred = folder_name_bokeh+"_" + model_name
    
    save_pred_images_from_folder(path_to_pred_images,
                                 L_name_pred_img,
                                 path_to_save=save_path,
                                 folder_name_bokeh_for_pred=folder_name_bokeh_for_pred,
                                 model_name = model_name)

    raw_img_names = df_csv['file_name'].apply(
        lambda x: Path(x).stem)
    df_csv['pred_img_path_bokeh'] = [os.path.join(
        save_path, folder_name_bokeh_for_pred, f"{x}_{model_name}.png") for x in raw_img_names]
    df_csv['pred_local_img_path'] = [os.path.join(
        folder_name_bokeh_for_pred, f"{x}_{model_name}.png") for x in raw_img_names]

    return df_csv

def main(base_plots_path, features_path, metrics_path, path_to_HF_dataset, path_to_gt_cleaned_mml,
         path_to_pred_files, path_to_pred_files_mml,path_to_cleaned_files_pred_mml, path_to_pred_images, 
         path_to_feature_doc, keep_ratio=0.05, save_dir="test_with_pred",scale_GT = 1, scale_pred = 1,
         folder_name_bokeh="images_for_bokeh", model_name=None):
    """Main function for data processing and visualization."""
    save_path = os.path.join(base_plots_path, save_dir)
    
    # Load feature and metrics CSVs
    path_to_csvs_feat = os.listdir(features_path)
    path_to_csvs_metrics = os.listdir(metrics_path)

    path_to_csvs_feat = [os.path.join(features_path, x) for x in path_to_csvs_feat]
    path_to_csvs_metrics = [os.path.join(metrics_path, x) for x in path_to_csvs_metrics if x.endswith(".csv")]

    path_to_csvs = path_to_csvs_feat + path_to_csvs_metrics
    print(path_to_csvs)

    # Load feature documentation
    feature_doc = json.load(open(path_to_feature_doc))

    # Load and validate data
    df_csv, HF_dataset = load_and_validate_data(path_to_csvs, path_to_HF_dataset)
    print(len(df_csv))
    print("here")
    #remove _basic from df_csv['file_name']
    df_csv['file_name'] = df_csv['file_name'].apply(lambda x: x.replace("_basic",""))
    # Filter filenames
    csv_filenames = df_csv['file_name'].tolist()

    HF_filenames = HF_dataset['img_name']
    print(len(csv_filenames))
    print(csv_filenames[:5])
    print(len(HF_filenames))
    print(HF_filenames[:5])
    print("hallo")
    csv_filenames_filter = filter_filenames(csv_filenames, HF_filenames, keep_ratio)
    print(len(csv_filenames_filter))
    print("here 2")
    # Filter datasets
    df_csv, images_filtered = filter_datasets(df_csv, HF_dataset, csv_filenames_filter)
    print(len(df_csv))
    print("here 3")
    print("columns of HF", HF_dataset.column_names)
    if "latex" in HF_dataset.column_names:
        df_csv = add_latex_strings(df_csv, HF_dataset, csv_filenames_filter)

    if "mml" in HF_dataset.column_names:
        print("adding mml strings")
        df_csv = add_mml_strings(df_csv, HF_dataset, csv_filenames_filter)
        df_csv = add_pred_mml_cleaned_strings(df_csv, path_to_cleaned_files_pred_mml)
        df_csv = add_cleaned_gt_mml(df_csv, path_to_gt_cleaned_mml)
    if path_to_csvs_feat:
        df_csv = add_pred_latex(df_csv, path_to_pred_files)
        df_csv = add_pred_mml(df_csv, path_to_pred_files_mml)

    # Save images and update CSV
    print("saving images and updating csv")
    print("here alpha")
    print(len(images_filtered))
    print(len(df_csv))
    df_csv = save_images_and_update_csv(df_csv, images_filtered, save_path, folder_name_bokeh)
    if model_name is None:
        model_name = Path(path_to_pred_images).name.split("_")[1]
    print(path_to_pred_images)
    #input("1")
    df_csv = save_pred_images_and_update_csv(df_csv, path_to_pred_images, images_filtered, save_path, folder_name_bokeh,model_name)

    # Generate Bokeh plot
    df_csv = generate_bokeh_plot_from_features(df_csv, save_path, feature_doc,model_name,reduce_factor=scale_GT, reduce_factor_pred=scale_pred)

    return df_csv

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate an interactive Bokeh report from benchmark outputs.")
    parser.add_argument("base_plots_path")
    parser.add_argument("features_path")
    parser.add_argument("metrics_path")
    parser.add_argument("path_to_HF_dataset")
    parser.add_argument("path_to_gt_cleaned_mml")
    parser.add_argument("path_to_pred_files")
    parser.add_argument("path_to_pred_files_mml")
    parser.add_argument("path_to_cleaned_files_pred_mml")
    parser.add_argument("path_to_pred_images")
    parser.add_argument("path_to_feature_doc")
    parser.add_argument("keep_ratio", type=float)
    parser.add_argument("save_dir")
    parser.add_argument("scale_GT", type=float)
    parser.add_argument("scale_pred", type=float)
    parser.add_argument("--folder-name-bokeh", default="images_for_bokeh")
    parser.add_argument("--model-name", default=None)
    args = parser.parse_args()

    csv_name = Path(args.path_to_pred_files).name

    df_csv = main(
        args.base_plots_path,
        args.features_path,
        args.metrics_path,
        args.path_to_HF_dataset,
        args.path_to_gt_cleaned_mml,
        args.path_to_pred_files,
        args.path_to_pred_files_mml,
        args.path_to_cleaned_files_pred_mml,
        args.path_to_pred_images,
        args.path_to_feature_doc,
        args.keep_ratio,
        args.save_dir,
        args.scale_GT,
        args.scale_pred,
        args.folder_name_bokeh,
        args.model_name,
    )

    df_csv.to_csv(os.path.join(args.base_plots_path, args.save_dir, csv_name + ".csv"))

# %%
