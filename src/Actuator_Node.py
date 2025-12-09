import paho.mqtt.client as mqtt
import time
import sys
import os

# --- CONFIGURAÇÕES GLOBAIS ---
BROKER_ADDRESS = "localhost"
PORT = 1883
TOPIC_SUBSCRIBE = "atuador/+/comando"  # Assina todos os comandos de atuador
# Requisito: Log das ações dos atuadores
LOG_FILE = os.path.join(os.path.dirname(__file__), "..", "logs", "Log_Atuadores.txt")

# Verifica se o ID do Atuador foi passado como argumento
if len(sys.argv) < 2:
    print(
        "ERRO: É necessário fornecer o ID do atuador. Ex: python Actuator_Node.py 001"
    )
    sys.exit(1)

ATUADOR_ID = sys.argv[1]

# --- FUNÇÃO DE LOG ---


def registrar_log_acao(comando, resultado):
    """Registra o comando recebido e a ação simulada no arquivo de log."""
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a") as f:
        f.write(
            f"[{timestamp}] ATUADOR {ATUADOR_ID}: COMANDO RECEBIDO: {comando} | AÇÃO SIMULADA: {resultado}\n"
        )
    print(f"[{timestamp}] ATUADOR {ATUADOR_ID} >> AÇÃO: {resultado}")


# --- EXECUÇÃO DE AÇÕES SIMULADAS ---


def executar_acao(comando):
    """Simula a execução da ação com base no comando."""
    resultado = ""

    if "Ligar Ar-Condicionado" in comando:
        resultado = "Ar-condicionado acionado (simulado)."
    elif "Apagar Luzes" in comando:
        resultado = "Luzes desligadas (simulado)."
    elif "Enviar Alerta de Manutenção" in comando:
        resultado = "Mensagem de alerta enviada ao sistema (simulado)."
    else:
        resultado = f"Comando desconhecido: {comando}"

    registrar_log_acao(comando, resultado)  # Registra o log


# --- MQTT CALLBACKS E INÍCIO ---


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"ATUADOR {ATUADOR_ID}: Conectado ao Broker MQTT com sucesso!")
        # Assina o tópico específico para este atuador
        client.subscribe(f"atuador/{ATUADOR_ID}/comando")
        print(f"ATUADOR {ATUADOR_ID}: Assinando tópico: atuador/{ATUADOR_ID}/comando")
    else:
        print(f"ATUADOR {ATUADOR_ID}: Falha na conexão. Código de erro: {rc}")


def on_message(client, userdata, msg):
    """Callback chamado quando um comando é recebido do Servidor de Contexto."""
    comando = msg.payload.decode()
    print(f"\n[COMANDO RECEBIDO] Tópico: {msg.topic}, Comando: {comando}")
    executar_acao(comando)  # Executa ações (simuladas)


def run_actuator():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, client_id=f"Actuator_{ATUADOR_ID}")
    client.on_connect = on_connect
    client.on_message = on_message

    try:
        client.connect(BROKER_ADDRESS, PORT, 60)
        client.loop_forever()

    except ConnectionRefusedError:
        print("ERRO: Conexão recusada. O Broker Mosquitto está rodando?")
    except Exception as e:
        print(f"Ocorreu um erro: {e}")


if __name__ == "__main__":
    run_actuator()
