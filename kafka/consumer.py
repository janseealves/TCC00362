# Consome "pedidos" como membro de um consumer group. Mesmo grupo = divide as partições;
# grupos diferentes = cada um recebe tudo. O offset fica salvo por grupo.
# Rodar: python consumer.py GRUPO   (Ctrl+C para sair)
import os, sys
from confluent_kafka import Consumer

grupo = sys.argv[1]
consumer = Consumer({
    "bootstrap.servers": os.getenv("KAFKA_BROKER", "localhost:9092"),
    "group.id": grupo,
    "auto.offset.reset": "earliest",  # grupo novo começa do início do log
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
    consumer.close()  # confirma offsets e sai do grupo
    print(f"[Consumer {grupo}] - encerrado")
