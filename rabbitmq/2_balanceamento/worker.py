import os, sys, time
import pika

nome = sys.argv[1]
peso = int(sys.argv[2]) if len(sys.argv) > 2 else 1
total = 0

conexao = pika.BlockingConnection(pika.ConnectionParameters(os.getenv("RABBIT_HOST", "localhost")))
canal = conexao.channel()
canal.queue_declare(queue="tarefas", durable=True)


def ao_receber(canal, metodo, props, corpo):
    global total
    total += 1
    print(f"[Worker {nome}] - {corpo.decode()} (total: {total})")
    time.sleep(0.3)
    canal.basic_ack(delivery_tag=metodo.delivery_tag)


# peso = nº de consumidores na fila; sem prefetch o round-robin é puro
for _ in range(peso):
    canal.basic_consume(queue="tarefas", on_message_callback=ao_receber)

print(f"[Worker {nome}] - peso {peso}, aguardando tarefas. Ctrl+C para sair")
try:
    canal.start_consuming()
except KeyboardInterrupt:
    print(f"\n[Worker {nome}] - encerrado")
