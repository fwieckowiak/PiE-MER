import pandas as pd
import matplotlib.pyplot as plt
import os
import sys

def plot_metrics(model, dataset):
    # File path
    path = f"data/pred/{model}/{dataset}/summary/averaged_metrics.csv"
    summary_path = f"data/pred/{model}/{dataset}/summary"
    os.makedirs(os.path.dirname(summary_path), exist_ok=True)
    # Load data
    df = pd.read_csv(path)
    metrics_of_interest = [
        "metric_mmlimage_exact_match",
        "metric_lateximage_exact_match",
        "metric_mmlimage_levenshtein_distance_normalized",
        "metric_lateximage_levenshtein_distance_normalized",
        "metric_latex_exact_match_token",
        "metric_mml_exact_match_token",
        "metric_cleanedmml_exact_match_token",
        "metric_lg_exact_match",
        "metric_image_levenshtein_distance_normalized",
        "metric_latex_levenshtein_token_normalized",
        "metric_mml_levenshtein_token_normalized",
        "metric_cleanedmml_levenshtein_token_normalized",
        "metric_lg_D_E_symlg",
        "metric_mmlimage_missing_from_pred",
        "metric_lateximage_missing_from_pred",
    ]

    df_sel = df[df["Metric"].isin(metrics_of_interest)].copy()
    df_sel["DisplayName"] = df_sel["Metric"]
    df_sel["Value(%)"] = df_sel["mean"] * 100

    # Plot
    plt.figure(figsize=(6, 4))
    df_sel.sort_values("Value(%)", ascending=True, inplace=True)
    plt.barh(df_sel["DisplayName"], df_sel["Value(%)"], color="skyblue")
    for index, value in enumerate(df_sel["Value(%)"]):
        plt.text(value + 1, index, f"{value:.2f}%", va='center', fontsize=10)

    plt.xlabel("Score (%)")
    plt.title(f"Performance - {model} / {dataset}")
    plt.grid(axis="x", linestyle="--", alpha=0.6)
    plt.tight_layout()
    #save in summary path
    plot_path = os.path.join(summary_path, f"{model}_{dataset}_performance.png")
    plt.savefig(plot_path)
    plt.close()



    # Text report
    report_lines = [f"Performance summary for {model} on {dataset}:"]
    for _, row in df_sel.iterrows():
        report_lines.append(f"- {row['DisplayName']}: {row['Value(%)']:.2f}%")
    report_lines.append("")
    report_text = "\n".join(report_lines)
    print(report_text)  
   
    # Save report
    summary_path = os.path.join(summary_path, "performance_summary.txt")
    with open(summary_path, "w") as f:
        f.write(report_text)
        

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python individual_result_summary.py <model_name> <dataset_name>")
        sys.exit(1)
    model_arg = sys.argv[1]
    dataset_arg = sys.argv[2]
    plot_metrics(model_arg, dataset_arg)

