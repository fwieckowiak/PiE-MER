#%%
import re
import os 

# Get the directory of the current file (token.py)
current_dir = os.path.dirname(os.path.abspath(__file__))
path_to_vocab = os.path.join(current_dir, "latex_vocab.txt")

# Read LaTeX vocabulary from the file
with open(path_to_vocab, encoding="latin-1", newline="\n") as f:
    vocab_lines = f.readlines()

vocab_lines = [line.strip() for line in vocab_lines]

# Sort LaTeX commands by length in descending order
latex_vocab = sorted(vocab_lines, key=len, reverse=True)

# Precompile regex pattern
escaped_commands = [re.escape(cmd) for cmd in latex_vocab]
command_pattern = "|".join(escaped_commands)
command_regex = re.compile(f"({command_pattern})")

def tokenize_latex_equation(equation):
    # Match LaTeX commands first
    tokenized_equation = command_regex.sub(r' \1 ', equation)
    print(tokenized_equation)

    # Remove extra whitespaces
    tokenized_equation = re.sub(r'\s+', ' ', tokenized_equation).strip()
    print(tokenized_equation)
    return tokenized_equation.split()

def get_latex_vocab():
    return latex_vocab

# Test input
latex_to_test = "\\inA\\begin{array}{c c} x^2 & 1 ] \\end{array}"
tokenize_latex_equation(latex_to_test)
#%%