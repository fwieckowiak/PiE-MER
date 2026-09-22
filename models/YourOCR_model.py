from utils import process_dataset, set_seed
import sys
import os



def predict(image, model):
    """Predict LaTeX from an image using your model, Edit this function
    if your model requires additional parameters or does not work with .predict()."""
    try:
        prediction = model.predict(image)
        return prediction, None
    except Exception as e:
        return None, str(e)

def load_model():
    """Load and return the model once before processing the dataset."""
    your_model_instance = # Load your model here
    return your_model_instance

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python YourOCR_model.py <path_to_dataset> <output_dir>")
        sys.exit(1)

    path_to_dataset = sys.argv[1]
    output_dir = sys.argv[2]
    report_dir = "reports"

    os.makedirs(report_dir, exist_ok=True)
    set_seed(42)

    #load only once out of the loop
    model_instance = load_model()

    process_dataset(
        path_to_dataset=path_to_dataset,
        output_dir=output_dir,
        model_func=predict,
        report_dir=report_dir,
        model_instance=model_instance
    )
