import zipfile
import os
import glob

def run_ingest():
    # Caminho relativo partindo de brain_python/ para ../data/
    data_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
    
    # 1. Localiza qualquer ZIP do Kaggle na pasta data
    zip_files = glob.glob(os.path.join(data_dir, "*.zip"))
    
    if not zip_files:
        print(f"[-] Erro: Nenhum arquivo .zip encontrado em {data_dir}")
        print("    Dica: Coloque o ZIP do Kaggle manualmente na pasta /data ou use 'kaggle datasets download'")
        return

    target_zip = zip_files[0]
    print(f"[+] Iniciando ingestão de: {os.path.basename(target_zip)}")

    # 2. Extração focada em CSV (o nosso 'diálogo bruto')
    with zipfile.ZipFile(target_zip, 'r') as zip_ref:
        csv_files = [f for f in zip_ref.namelist() if f.endswith('.csv')]
        if not csv_files:
            print("[-] Nenhum CSV encontrado dentro do ZIP.")
            return
            
        for file in csv_files:
            print(f"[+] Extraindo: {file}")
            zip_ref.extract(file, data_dir)

    print("[!] Ingestão concluída com sucesso.")

if __name__ == "__main__":
    run_ingest()

