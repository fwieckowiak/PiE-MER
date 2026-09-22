# %%
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from bench_MER_HF.utils import save_csv
from datasets import load_from_disk
import pandas as pd
from bench_MER_HF.tokenizer_latex import tokenize_latex_equation, get_latex_vocab


# %%


latex_vocab = get_latex_vocab()


def bag_of_latex_tokens(tokenized_eq):
    bag = [0] * len(latex_vocab)
    for token in tokenized_eq:
        if token in latex_vocab:
            bag[latex_vocab.index(token)] = 1
    return bag


def len_token(tokenized_eq):
    return len(tokenized_eq)


def len_char(raw_eq):
    return len(raw_eq)


def max_depth(raw_eq):
    depth = 0
    max_depth = 0
    for token in raw_eq:
        if token == "{":
            depth += 1
            max_depth = max(max_depth, depth)
        elif token == "}":
            depth -= 1
    return max_depth


def fetures_of_one_eq(content):
    # remove leading and trailing $$
    content = content.strip("$")
    # remove any instance of "\n"
    content = content.replace("\n", "")
    # remove leading and trailing spaces
    content = content.strip()

    tokenized_eq = tokenize_latex_equation(content)
    bag = bag_of_latex_tokens(tokenized_eq)
    len_tokenized_eq = len_token(tokenized_eq)
    len_raw_eq = len_char(content)
    max_depth_raw_eq = max_depth(content)
    return [bag, len_tokenized_eq, len_raw_eq, max_depth_raw_eq]


def generate_features(path_to_relevant_data):

    import tqdm

    L_files_in_dir = os.listdir(path_to_relevant_data)
    data_for_df = []
    for file in tqdm.tqdm(L_files_in_dir, desc="Processing files"):
        full_file_path = os.path.join(path_to_relevant_data, file)
        with open(full_file_path, "r") as f:
            content = f.read()
            row = fetures_of_one_eq(content)

        data_for_df.append([full_file_path] + row)
    df = pd.DataFrame(data_for_df, columns=['file_name',
                                            'feature_latex_bag_of_tokens',
                      'feature_latex_len_tokenized_eq',
                      'feature_latex_len_raw_eq',
                      'feature_latex_max_depth_raw_eq'])

    return df


if __name__ == "__main__":
    """
    sys.argv[1]: path to the directory containing the relevant files
    sys.argv[2]: path to the directory where the output dataframe should be saved
    """
    # use sys.argv to get path to relevant data
    path_to_relevant_data = sys.argv[1]
    path_to_save_dir = sys.argv[2]
    df = generate_features(path_to_relevant_data)
    feature_type = "latex-strings"
    save_csv(df, feature_type, path_to_save_dir)


# %%
