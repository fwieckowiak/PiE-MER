from datasets import load_from_disk
import json
from pathlib import Path

def get_project_root():
    return Path(__file__).resolve().parent.parent


def get_dpi_config():
    project_root = get_project_root()
    registry_path = project_root / "configs" / "project_registry.json"
    with registry_path.open("r", encoding="utf-8") as handle:
        registry = json.load(handle)

    dpi_settings = {}
    for item in registry.get("datasets", []):
        if isinstance(item, dict):
            dpi_settings[f"{item['name']}_Dataset_HF"] = int(item.get("dpi", 300))
    for item in registry.get("models", []):
        if isinstance(item, dict):
            dpi_settings[item["name"]] = int(item.get("dpi", 300))
    return dpi_settings


def import_and_resize(path_to_dataset, model_name):
    print("Loading dataset...")
    full_dataset = load_from_disk(path_to_dataset)
    test_set = full_dataset['test']



    # Load DPI settings from JSON
    dpi_settings = get_dpi_config()
    
    HF_dataset_name = path_to_dataset.split("/")[-1]
    original_dpi = dpi_settings[HF_dataset_name]
    
    # Retrieve model name from any source (can be extracted from environment variables or args)
    if not model_name.endswith("R"):
        target_dpi = dpi_settings[HF_dataset_name]
    else:
        target_dpi = dpi_settings[model_name]
    

    print(f"Original DPI for {HF_dataset_name}: {original_dpi}")
    print(f"Target DPI for {model_name}: {target_dpi}")
    if original_dpi != target_dpi or "mathnet" in model_name:
        print("resizing")



        if "mathnet" in model_name or "im2latexG" in model_name:
                import cv2
                import numpy as np
                from PIL import Image
                print("Using OpenCV for resizing (mathnetR or im2latexG)")

                def resize_with_cv2(example):
                    pil_img = example["image"].convert("RGB")  # Ensure it's in RGB mode
                    img_array = np.array(pil_img)  # Convert to NumPy array

                    # Compute new size
                    new_size = (pil_img.width * target_dpi // original_dpi, 
                                pil_img.height * target_dpi // original_dpi)

                    # Resize with OpenCV
                    resized_array = cv2.resize(img_array, new_size, interpolation=cv2.INTER_LANCZOS4)

                    # Convert back to PIL Image
                    resized_pil = Image.fromarray(resized_array)

                    return {"image": resized_pil}

                test_set = test_set.map(resize_with_cv2, num_proc=4)

                
                print("Resizing completed.")
        
        else:
            print("Using PIL for resizing (default case)")
            test_set = test_set.map(
                lambda x: {"image": x["image"].resize((x["image"].width * target_dpi // original_dpi, 
                                                        x["image"].height * target_dpi // original_dpi))}, 
                num_proc=4
            )

        #temp : lets try with  cv2.resize instead
    else:

        print("no resizing needed")


    return test_set