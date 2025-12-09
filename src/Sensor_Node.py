import paho.mqtt.client as mqtt
import time
import random
import json
import sys
import os

# --- CONFIGURAÇÕES GLOBAIS ---
BROKER_ADDRESS = "localhost"
PORT = 1883
TOPIC_BASE = "sala"

# Verifica se o ID da sala foi passado como argumento
if len(sys.argv) < 2:
    print("ERRO: É necessário fornecer o ID da sala. Ex: python Sensor_Node.py 001")
    sys.exit(1)

SALA_ID = sys.argv[1]  # Pega o primeiro argumento (ID da sala)
TOPIC_PUBLISH = f"{TOPIC_BASE}/{SALA_ID}/dados"
# O log fica um nível acima na pasta 'logs' (Requisito: Log de cada leitura enviada)
LOG_FILE = os.path.join(os.path.dirname(__file__), "..", "logs", "Log_Sensores.txt")

# --- LÓGICA DE SIMULAÇÃO DE DADOS ---


def gerar_dados():
    """Gera dados simulados (temperatura, luminosidade, presença/pessoas)."""
    # Simula a probabilidade de a sala estar ocupada
    presenca = random.choices([True, False], weights=[0.8, 0.2], k=1)[0]

    if presenca:
        # Cenário com pessoas: pode ficar lotada e quente
        temp = random.uniform(24.0, 30.0)  # Temperatura
        pessoas = random.randint(1, 35)  # Número aproximado de pessoas (simulado)
        luminosidade = random.randint(400, 700)  # Luminosidade
    else:
        # Cenário sem pessoas (sala vazia)
        temp = random.uniform(20.0, 24.0)
        pessoas = 0
        luminosidade = random.randint(5, 150)

    dados = {
        "sala_id": SALA_ID,
        "temperatura": round(temp, 2),
        "luminosidade": luminosidade,
        "pessoas_simuladas": pessoas,
        "timestamp": time.time(),
    }
    return json.dumps(dados)


# --- FUNÇÃO DE LOG ---


def registrar_log(mensagem):
    """Registra a leitura do sensor no arquivo de log."""
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a") as f:
        f.write(
            f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] SENSOR {SALA_ID}: {mensagem}\n"
        )


# --- MQTT CALLBACKS E LOOP DE EXECUÇÃO ---


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"SENSOR {SALA_ID}: Conectado ao Broker MQTT com sucesso!")
    else:
        print(f"SENSOR {SALA_ID}: Falha na conexão. Código de erro: {rc}")


def run_sensor():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, client_id=f"Sensor_{SALA_ID}")
    client.on_connect = on_connect

    try:
        client.connect(BROKER_ADDRESS, PORT, 60)
        client.loop_start()

        print(f"SENSOR {SALA_ID} pronto para publicar no tópico: {TOPIC_PUBLISH}")

        while True:
            payload = gerar_dados()

            client.publish(TOPIC_PUBLISH, payload)

            print(f"Publicado no tópico {TOPIC_PUBLISH}: {payload}")
            registrar_log(f"PUBLICOU -> {payload}")

            time.sleep(5)  # Envia a cada 5 segundos

    except ConnectionRefusedError:
        print("ERRO: Conexão recusada. O Broker Mosquitto está rodando?")
    except Exception as e:
        print(f"Ocorreu um erro inesperado: {e}")


if __name__ == "__main__":
    run_sensor()
