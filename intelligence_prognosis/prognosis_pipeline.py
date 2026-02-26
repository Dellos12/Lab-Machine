
import csv
import os
import time

def log_prognosis_entry(node_id, stress, rul, status):
    log_file = "../logs/prognosis_data.csv"
    file_exists = os.path.isfile(log_file)
    
    with open(log_file, "a", newline='') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp", "node_id", "stress_index", "rul_estimate", "status"])
        
        writer.writerow([
            time.strftime("%Y-%m-%d %H:%M:%S"),
            node_id,
            f"{stress:.4f}",
            f"{rul:.2f}",
            status
        ])

# Este script pode ser importado pelo Predictor para salvar cada ciclo de análise.
