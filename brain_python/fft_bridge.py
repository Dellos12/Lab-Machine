import numpy as np
import h5py
import os
import time
from pythonosc import udp_client
from scipy.signal import butter, lfilter

def apply_lowpass(data, cutoff, fs, order=5):
    nyq = 0.5 * fs
    normal_cutoff = cutoff / nyq
    b, a = butter(order, normal_cutoff, btype='low', analog=False)
    return lfilter(b, a, data)

def start_active_bridge():
    # Caminhos Absolutos para o PWD /home/devildev/lab_machine_dialogue
    h5_path = "/home/devildev/lab_machine_dialogue/data/machine_dialogue.h5"
    
    # Configuração de Fluxo Duplo (OF e Predictor)
    client_of = udp_client.SimpleUDPClient("127.0.0.1", 12345)
    client_pred = udp_client.SimpleUDPClient("127.0.0.1", 12346)
    
    fs = 12000
    cutoff = 1800
    n_fft = 64

    print("[+] DISPOSITIVO LIGADO: Iniciando deslocamento de trajetória no Hiperplano...")

    with h5py.File(h5_path, 'r') as hf:
        sinal_bruto = hf['telemetry'][:, 0]
        sinal_filtrado = apply_lowpass(sinal_bruto, cutoff, fs)

        # Loop de Processamento (O Ciclo Ativo)
        for i in range(0, len(sinal_filtrado) - n_fft, 16):
            janela = sinal_filtrado[i : i + n_fft] * np.hanning(n_fft)
            fft_mag = np.abs(np.fft.rfft(janela))
            fft_norm = (fft_mag / (np.max(fft_mag) + 1e-6)) * 120
            
            # --- DINÂMICA DE DESLOCAMENTO (SINAIS E SISTEMAS) ---
            # Simulamos a 'Rampa de Aceleração' do dispositivo
            tempo_fator = i / fs
            angulo = i * 0.02  # Velocidade angular do deslocamento
            
            # O raio expande se a energia sobe (Indica afastamento da norma)
            energia_pico = np.max(fft_norm)
            raio = 6.0 + (energia_pico * 0.05) 
            
            x_pos = np.cos(angulo) * raio
            z_pos = np.sin(angulo) * raio
            
            # Ângulo de Deriva (A Direção do sinal no Manifold)
            deriva = np.arctan2(z_pos, x_pos)
            
            # Payload OSC: [ID, X, Z, ...Bins de FFT]
            payload = [i, float(x_pos), float(z_pos)] + fft_norm.tolist()
            
            # Disparo para o Estágio 1 (OF) e Estágio 2 (Predictor)
            client_of.send_message("/bearing/fft", payload)
            client_pred.send_message("/bearing/fft", payload)
            
            # Envia a semântica da trajetória para o Predictor
            client_pred.send_message("/bearing/trajectory", [float(deriva), float(raio)])
            
            if i % 3200 == 0:
                print(f"[TRAJETÓRIA] Amostra {i} | Ângulo: {deriva:.2f} rad | Raio: {raio:.1f}")

            time.sleep(0.016) # Sincronia com 60FPS

if __name__ == "__main__":
    start_active_bridge()

