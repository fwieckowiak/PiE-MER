#!/bin/bash

#run add_all_dataset.py, run_all_preds.py and compute_all_metrics.py

python3 add_all_dataset.py
python3 run_all_preds.py
python3 compute_all_metrics.py
python3 generate_all_table_summary.py