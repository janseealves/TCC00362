import json, os, sys
from confluent_kafka import Producer

N = int(sys.argv[1]) if len(sys.argv) > 1 else 9
producer = Producer({"bootstrap.servers": os.getenv("KAFKA_BROKER", "localhost:9092")})

def entregue(erro, msg):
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

producer.flush()
