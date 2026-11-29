import os, sys
from confluent_kafka import Consumer

grupo = sys.argv[1]
consumer = Consumer({
    "bootstrap.servers": os.getenv("KAFKA_BROKER", "localhost:9092"),
    "group.id": grupo,
    "auto.offset.reset": "earliest",
})

def on_assign(consumer, particoes):
    print(f"[Consumer {grupo}] - partições atribuídas: {sorted(p.partition for p in particoes)}")

consumer.subscribe(["pedidos"], on_assign=on_assign)
print(f"[Consumer {grupo}] - aguardando mensagens...")
try:
    while True:
        msg = consumer.poll(1.0)
        if msg is None:
            continue
        if msg.error():
            print(f"[Consumer {grupo}] - erro: {msg.error()}")
            continue
        print(f"[Consumer {grupo}] - partição {msg.partition()} | offset {msg.offset()} | chave {msg.key().decode()} | valor {msg.value().decode()}")
except KeyboardInterrupt:
    pass
finally:
    consumer.close()
    print(f"[Consumer {grupo}] - encerrado")
