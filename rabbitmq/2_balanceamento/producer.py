# Balanceamento de carga: publica N tarefas numa fila durável compartilhada por vários workers.
# Inicie os workers ANTES do producer (o RabbitMQ despacha no momento da publicação).
# Rodar: python producer.py [N=12]
import os, sys
import pika

n = int(sys.argv[1]) if len(sys.argv) > 1 else 12

conexao = pika.BlockingConnection(pika.ConnectionParameters(os.getenv("RABBIT_HOST", "localhost")))
canal = conexao.channel()
canal.queue_declare(queue="tarefas", durable=True)

for i in range(1, n + 1):
    # exchange="" é o default exchange: a routing_key é o nome da fila
    canal.basic_publish(exchange="", routing_key="tarefas", body=f"tarefa {i}")
    print(f"[Producer] - publicou tarefa {i}")

conexao.close()
