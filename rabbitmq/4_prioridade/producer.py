import os
import pika

conexao = pika.BlockingConnection(pika.ConnectionParameters(os.getenv("RABBIT_HOST", "localhost")))
canal = conexao.channel()
canal.queue_declare(queue="fila_prioridade", arguments={"x-max-priority": 10})

for prioridade in [3, 9, 1, 7, 5, 10, 2, 8]:
    canal.basic_publish(
        exchange="", routing_key="fila_prioridade", body=f"mensagem com prioridade {prioridade}",
        properties=pika.BasicProperties(priority=prioridade),
    )
    print(f"[Producer] - publicou mensagem com prioridade {prioridade}")

conexao.close()
