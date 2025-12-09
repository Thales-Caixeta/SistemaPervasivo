import paho.mqtt.client as mqtt
import json
import time
import os

# --- CONFIGURAÇÕES GLOBAIS ---
BROKER_ADDRESS = "localhost"
PORT = 1883
TOPIC_SUBSCRIBE = "sala/+/dados"  # Assina o tópico de dados de TODAS as salas
TOPIC_COMMAND_BASE = (
    "atuador"  # Tópico para publicar comandos (ex: atuador/001/comando)
)
# Requisito: Log de decisões do servidor
LOG_FILE = os.path.join(os.path.dirname(__file__), "..", "logs", "Log_Decisoes.txt")

# --- REGRAS DE CONTEXTO (Situações Pervasivas) ---
MAX_PESSOAS_LOTACAO = 25
MAX_TEMP_DESCONFORTO = 27.0  # Temperatura acima do limite
MIN_LUZ_ADEQUADA = 400

# --- FUNÇÃO DE LOG ---


def registrar_log_decisao(sala_id, contexto, comando=None):
    """Registra a decisão tomada pelo servidor no log."""
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")

    if comando:
        log_msg = f"CONTEXTO: {contexto} | COMANDO ENVIADO: {comando}"
    else:
        log_msg = f"CONTEXTO: {contexto} | AÇÃO: Nenhuma ação automática necessária."

    with open(LOG_FILE, "a") as f:
        f.write(f"[{timestamp}] SALA {sala_id}: {log_msg}\n")

    print(f"[{timestamp}] SALA {sala_id} >> {log_msg}")


# --- PROCESSAMENTO BASEADO EM CONTEXTO ---


def on_message(client, userdata, msg):
    """Callback chamado quando uma mensagem de sensor é recebida."""
    try:
        dados = json.loads(msg.payload.decode())
        sala_id = dados["sala_id"]
        temperatura = dados["temperatura"]
        pessoas = dados["pessoas_simuladas"]
        luminosidade = dados["luminosidade"]

        contexto = "Normal"
        comando_atuador = None
        atuador_alvo = "001"  # Atuador genérico

        print(
            f"\n[RECEBIDO] Sala {sala_id}: Temp={temperatura}°C, Pessoas={pessoas}, Luz={luminosidade}lux"
        )

        # 1. Regra: Sala Lotada e Quente (Sala cheia e temperatura acima do limite)
        if pessoas >= MAX_PESSOAS_LOTACAO and temperatura > MAX_TEMP_DESCONFORTO:
            contexto = "Sala Lotada e Quente"
            comando_atuador = "Ligar Ar-Condicionado"  # Envia recomendação

        # 2. Regra: Economia de Energia (Sala vazia e luminosidade inadequada/alta)
        elif pessoas == 0 and luminosidade >= MIN_LUZ_ADEQUADA:
            contexto = "Sala Vazia com Luz Acesa"
            comando_atuador = "Apagar Luzes"  # Envia recomendação

        # 3. Regra: Alerta de Superaquecimento (Temperatura muito alta sem pessoas)
        elif temperatura > 30.0 and pessoas < 5:
            contexto = "Temperatura Elevada Inexplicada"
            comando_atuador = "Enviar Alerta de Manutenção"  # Envia recomendação

        # --- EXECUÇÃO DA AÇÃO (Envia comando para o atuador) ---
        if comando_atuador:
            topic_publish = f"{TOPIC_COMMAND_BASE}/{atuador_alvo}/comando"

            client.publish(topic_publish, comando_atuador)

            registrar_log_decisao(sala_id, contexto, comando_atuador)  # Log de decisões
        else:
            registrar_log_decisao(sala_id, contexto)

    except json.JSONDecodeError:
        print("Erro ao decodificar JSON.")
    except Exception as e:
        print(f"Erro no processamento da mensagem: {e}")


# --- CONFIGURAÇÃO MQTT E INÍCIO ---


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"SERVIDOR DE CONTEXTO: Conectado ao Broker MQTT com sucesso!")
        client.subscribe(TOPIC_SUBSCRIBE)
        print(f"SERVIDOR DE CONTEXTO: Assinando tópico: {TOPIC_SUBSCRIBE}")
    else:
        print(f"SERVIDOR DE CONTEXTO: Falha na conexão. Código de erro: {rc}")


def run_server():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, "Context_Server")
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
    run_server()
