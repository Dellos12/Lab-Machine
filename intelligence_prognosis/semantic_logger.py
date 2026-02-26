
import time
import os

class SemanticLogger:
    def __init__(self):
        # Caminho absoluto baseado no seu PWD /home/devildev/lab_machine_dialogue
        self.log_path = "/home/devildev/lab_machine_dialogue/logs/semantic_signatures.log"
        self._ensure_log_exists()
        print(f"[+] Logger Semântico Ativo: Gravando em {self.log_path}")

    def _ensure_log_exists(self):
        log_dir = os.path.dirname(self.log_path)
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)

    def translate_state(self, angle, stress, rul):
        """
        Traduz a Geometria e a Física do sinal em Sentenças Lógicas.
        """
        # Lógica de Classificação Semântica
        if rul < 200:
            return "RUPTURA_CRÍTICA: Colapso topológico iminente. Circuito de dados aberto."
        elif stress > 1.2:
            return "DERIVA_ACELERADA: Tendência de falha exponencial detectada."
        elif abs(angle) > 2.5:
            return "FASE_ANÔMALA: O deslocamento atingiu a borda do manifold seguro."
        else:
            return "OPERAÇÃO_NOMINAL: Circuito alinhado com as normas. Fluxo laminar."

    def write_event(self, angle, stress, rul):
        """
        Registra a Assinatura da Telemetria no momento do deslocamento.
        """
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        estado = self.translate_state(angle, stress, rul)
        
        # Construção da Assinatura Semântica
        log_entry = (
            f"[{timestamp}] | Ângulo: {angle:+.2f} rad | "
            f"Stress: {stress:.2f} | RUL: {rul:.0f}f | "
            f"ASSINATURA: {estado}\n"
        )

        try:
            with open(self.log_path, "a") as f:
                f.write(log_entry)
            
            # Se for um estado crítico, mostramos no terminal do estágio 2
            if "CRÍTICA" in estado or "ANÔMALA" in estado:
                print(f"[!] {log_entry.strip()}")
                
        except Exception as e:
            print(f"[-] Falha ao escrever no log semântico: {e}")

# Instância Global para ser usada pelo FailurePredictor
logger = SemanticLogger()

if __name__ == "__main__":
    # Teste de Sanidade do Logger
    logger.write_event(0.0, 0.1, 9999)
    print("[+] Teste de log concluído.")
