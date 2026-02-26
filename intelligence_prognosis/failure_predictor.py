
import numpy as np
import os
import time
from pythonosc import dispatcher, osc_server, udp_client

# Silenciar logs desnecessários do TensorFlow para manter o foco no nosso log
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3' 
from tensorflow.keras.models import load_model

# Importação da nossa inteligência semântica
try:
    from semantic_logger import logger
except ImportError:
    print("[-] Erro: semantic_logger.py não encontrado.")

class FailurePredictorLSTM:
    def __init__(self):
        # 1. CONFIGURAÇÃO DE CAMINHOS E MODELO
        self.base_path = "/home/devildev/lab_machine_dialogue"
        self.model_path = os.path.join(self.base_path, "data/failure_lstm_model.h5")
        self.threshold_ruptura = 450.0
        
        # Buffer para alimentar a memória da LSTM (Window Size do Treino)
        self.data_buffer = []
        self.window_size = 50 
        
        # Estado atual da trajetória
        self.current_angle = 0.0
        
        # Ponte de saída para o openFrameworks (Porta 12345)
        self.client_of = udp_client.SimpleUDPClient("127.0.0.1", 12345)

        # 2. CARREGAMENTO DO CÉREBRO TREINADO (ESTÁGIO 2)
        if os.path.exists(self.model_path):
            print(f"[+] Carregando Inteligência Neural: {self.model_path}")
            self.model = load_model(self.model_path, compile=False)
            print("[+] Modelo LSTM acoplado com sucesso ao fluxo de dados.")
        else:
            print(f"[-] ERRO: Modelo {self.model_path} não encontrado! Execute o trainer.py primeiro.")
            exit()

    def handle_trajectory(self, address, *args):
        """ Captura a deriva angular do Estágio 1 """
        self.current_angle = args[0]

    def handle_fft(self, address, *args):
        """ Processa o espectro e realiza a predição via Rede Neural """
        try:
            fft_bins = args[3:]
            energia_atual = np.max(fft_bins)
            
            # Alimenta a memória da rede
            self.data_buffer.append(energia_atual)
            if len(self.data_buffer) > self.window_size:
                self.data_buffer.pop(0)

            rul_predito = 9999.0
            tendencia = 0.0

            # 3. INFERÊNCIA NEURAL (A INTELIGÊNCIA EM AÇÃO)
            if len(self.data_buffer) == self.window_size:
                # Prepara o dado para o formato da rede: (batch, timesteps, features)
                input_data = np.array(self.data_buffer).reshape(1, self.window_size, 1)
                
                # A rede prevê a energia baseada no padrão histórico (Sinais e Sistemas)
                predicao = self.model.predict(input_data, verbose=0)
                energia_futura = float(predicao[0][0])
                
                # Calcula a tendência baseada na 'visão de futuro' da rede
                tendencia = energia_futura - energia_atual
                
                if tendencia > 0.001:
                    distancia_ate_colapso = self.threshold_ruptura - energia_atual
                    rul_predito = max(0.0, distancia_ate_colapso / (tendencia + 1e-6))

            # 4. FECHAMENTO DO CIRCUITO SEMÂNTICO
            logger.write_event(self.current_angle, tendencia, rul_predito)
            
            # Devolve o Prognóstico para o HUD do openFrameworks
            self.client_of.send_message("/bearing/prognosis", [
                float(rul_predito), 
                float(tendencia), 
                float(self.current_angle)
            ])

        except Exception as e:
            print(f"[-] Erro na inferência neural: {e}")

if __name__ == "__main__":
    predictor = FailurePredictorLSTM()
    
    disp = dispatcher.Dispatcher()
    disp.map("/bearing/fft", predictor.handle_fft)
    disp.map("/bearing/trajectory", predictor.handle_trajectory)

    # SERVIDOR DE INTELIGÊNCIA NA PORTA 12346
    try:
        server = osc_server.ThreadingOSCUDPServer(("127.0.0.1", 12346), disp)
        print("[+] Estágio 2: Monitor Neural rodando. Mapeando o colapso no tempo...")
        server.serve_forever()
    except Exception as e:
        print(f"[-] Erro ao abrir servidor de inteligência: {e}")
