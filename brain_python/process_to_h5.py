import pandas as pd
import h5py
import numpy as np
import os

def build_h5_archive(csv_path, h5_path):
    print(f"Lendo binários de: {csv_path}")
    
    # Lendo o dataset (ajuste o nome do arquivo se necessário)
    df = pd.read_csv(csv_path)
    
    # Selecionando apenas o "vocabulário" da máquina (dados numéricos)
    # Ex: Air temperature, Process temperature, Rotational speed, Torque, Tool wear
    data_numeric = df.select_dtypes(include=[np.number]).values
    column_names = df.select_dtypes(include=[np.number]).columns.tolist()

    with h5py.File(h5_path, 'w') as hf:
        # Criando o dataset com compressão GZIP para otimizar espaço
        dset = hf.create_dataset('telemetry', 
                                 data=data_numeric, 
                                 compression="gzip", 
                                 compression_opts=9)
        
        # Armazenando metadados (os nomes das colunas são as "palavras" do diálogo)
        hf.attrs['columns'] = [n.encode('ascii', 'ignore') for n in column_names]
        
    print(f"Arquivo HDF5 gerado: {h5_path}")
    print(f"Formato da matriz: {data_numeric.shape}")

if __name__ == "__main__":
    csv_input = './data/predictive_maintenance.csv' # Verifique o nome exato no seu folder
    h5_output = './data/machine_dialogue.h5'
    build_h5_archive(csv_input, h5_output)

