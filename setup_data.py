
import os
import zipfile
from kaggle.api.kaggle_api_extended import KaggleApi

def download_and_extract():
    # Inicializa API
    api = KaggleApi()
    api.authenticate()

    dataset = 'shivamb/machine-predictive-maintenance-classification'
    data_path = './data'
    
    print(f"Baixando dataset {dataset}...")
    # Baixa apenas se o arquivo não existir
    api.dataset_download_files(dataset, path=data_path, unzip=False)
    
    zip_file = f"{data_path}/machine-predictive-maintenance-classification.zip"
    
    print("Extraindo binários...")
    with zipfile.ZipFile(zip_file, 'r') as zip_ref:
        zip_ref.extractall(data_path)
    
    print(f"Sucesso! Arquivos disponíveis em: {os.listdir(data_path)}")

if __name__ == "__main__":
    download_and_extract()
