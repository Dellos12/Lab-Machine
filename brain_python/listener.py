
from pythonosc import dispatcher, osc_server
import h5py

def handle_fault(unused_addr, node_id):
    print(f"[!] SNAPSHOT RECEBIDO: Ruptura no nó {node_id}")
    # Aqui você pode salvar essa linha do HDF5 em um log de falhas crítico
    with h5py.File('../data/machine_dialogue.h5', 'r') as hf:
        fault_data = hf['telemetry'][node_id]
        print(f"    Assinatura do Erro: {fault_data}")

dispatch = dispatcher.Dispatcher()
dispatch.map("/machine/snapshot/fault", handle_fault)

server = osc_server.ThreadingOSCUDPServer(("127.0.0.1", 12346), dispatch)
print("[+] Escutando feedback da Membrana IA na porta 12346...")
server.serve_forever()
