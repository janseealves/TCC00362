# Publica N eventos no tópico "pedidos". A CHAVE (cliente) define a partição:
# mesma chave -> sempre a mesma partição -> ordem garantida por chave.
# Rodar: python producer.py [N=9]
import json, os, sys
from confluent_kafka import Producer

N = int(sys.argv[1]) if len(sys.argv) > 1 else 9
producer = Producer({"bootstrap.servers": os.getenv("KAFKA_BROKER", "localhost:9092")})

def entregue(erro, msg):
    # Chamado quando o broker confirma (ou rejeita) a gravação
    pedido = json.loads(msg.value())["pedido"]
    if erro:
        print(f"[Producer] - pedido {pedido} falhou: {erro}")
    else:
        print(f"[Producer] - pedido {pedido} (chave={msg.key().decode()}) -> partição {msg.partition()}, offset {msg.offset()}")

clientes = ["ana", "carla", "eva"]  # cada chave cai numa partição diferente
for i in range(1, N + 1):
    cliente = clientes[(i - 1) % 3]
    evento = {"pedido": i, "cliente": cliente, "valor": 10 * i}
    producer.produce("pedidos", key=cliente, value=json.dumps(evento), callback=entregue)

producer.flush()  # espera todas as confirmações
