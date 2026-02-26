import h5py
import umap
import pandas as pd
import numpy as np
import os
import pickle

def run_umap_3d():
    # 1. Gerenciamento de Caminhos Absolutos (Resolve o erro FileNotFoundError)
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(base_dir, "..", "data")
    
    h5_path = os.path.join(data_dir, "machine_dialogue.h5")
    model_path = os.path.join(data_dir, "umap_model_3d.pkl")
    coords_path = os.path.join(data_dir, "umap_coords_3d.csv")

    # Verifica se o arquivo H5 realmente existe antes de abrir
    if not os.path.exists(h5_path):
        print(f"[-] Erro: Arquivo não encontrado em {h5_path}")
        print("    Certifique-se de rodar o process_to_h5.py primeiro.")
        return

    print(f"[+] Abrindo memória HDF5: {h5_path}")
    with h5py.File(h5_path, 'r') as hf:
        data = hf['telemetry'][:]
        
    print(f"[+] Iniciando Álgebra Topológica (UMAP) para 3D em {data.shape} pontos...")
    
    # 2. Configuração do UMAP para Espaço Volumétrico
    # n_neighbors: 30 (ajuda a manter a estrutura global em 3D)
    # n_components: 3 (Gera coordenadas X, Y, Z para o openFrameworks)
    reducer = umap.UMAP(n_neighbors=30, 
                        min_dist=0.1, 
                        n_components=3, 
                        metric='euclidean',
                        random_state=42)

    # O "Cérebro" calcula a posição de cada bit no espaço 3D
    embedding = reducer.fit_transform(data)

    print("[+] Salvando geometria 3D e modelo...")
    
    # Salvando as coordenadas X, Y, Z
    df_coords = pd.DataFrame(embedding, columns=['x', 'y', 'z'])
    df_coords.to_csv(coords_path, index=False)

    # Salvando o modelo para transformações futuras
    with open(model_path, 'wb') as f:
        pickle.dump(reducer, f)

    print(f"[!] Sucesso! Nuvem de pontos 3D gerada em: {coords_path}")

if __name__ == "__main__":
    run_umap_3d()

