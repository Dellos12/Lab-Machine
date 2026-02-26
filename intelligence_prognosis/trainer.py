
import numpy as np
import pandas as pd
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
import h5py
import pickle

def prepare_sequences(data, window_size=50):
    """ Transforma o sinal em janelas temporais para a memória da LSTM """
    X, y = [], []
    for i in range(len(data) - window_size):
        X.append(data[i:(i + window_size)])
        # O alvo é a energia 10 frames no futuro (Previsão)
        y.append(data[i + window_size])
    return np.array(X), np.array(y)

def train_failure_model():
    h5_path = "../data/machine_dialogue.h5"
    model_save_path = "../data/failure_lstm_model.h5"

    print("[+] Carregando dados para treinamento...")
    with h5py.File(h5_path, 'r') as hf:
        # Usamos a vibração purificada para o treino
        signal = hf['telemetry'][:, 0]
        # Normalização (Sinais e Sistemas)
        signal = (signal - np.mean(signal)) / np.std(signal)

    X, y = prepare_sequences(signal)
    
    # Divisão Treino/Teste (80/20)
    split = int(0.8 * len(X))
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]

    # 3. ARQUITETURA DA REDE (O CÉREBRO)
    model = Sequential([
        LSTM(64, input_shape=(X_train.shape[1], 1), return_sequences=True),
        Dropout(0.2),
        LSTM(32),
        Dense(16, activation='relu'),
        Dense(1) # Saída: Nível de estresse futuro
    ])

    model.compile(optimizer='adam', loss='mse')
    print("[+] Iniciando treinamento da Inteligência Preditiva...")
    
    model.fit(X_train, y_train, epochs=10, batch_size=32, validation_data=(X_test, y_test))
    
    model.save(model_save_path)
    print(f"[!] Treinamento concluído. Modelo salvo em {model_save_path}")

if __name__ == "__main__":
    train_failure_model()
