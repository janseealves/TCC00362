# Prioridade: o consumidor deve iniciar DEPOIS do producer; senão as mensagens são entregues
# assim que chegam, sem acúmulo na fila para o broker reordenar. Prefetch 1 + ack manual
# fazem o broker escolher a próxima mensagem de maior prioridade a cada ack.
# Rodar: python consumer.py
import os
import pika

conexao = pika.BlockingConnection(pika.ConnectionParameters(os.getenv("RABBIT_HOST", "localhost")))
canal = conexao.channel()
canal.queue_declare(queue="fila_prioridade", arguments={"x-max-priority": 10})
canal.basic_qos(prefetch_count=1)


def ao_receber(canal, metodo, props, corpo):
    print(f"[Consumer] - prioridade={props.priority} corpo={corpo.decode()!r}")
    canal.basic_ack(delivery_tag=metodo.delivery_tag)


canal.basic_consume(queue="fila_prioridade", on_message_callback=ao_receber)
print("[Consumer] - aguardando mensagens. Ctrl+C para sair")
try:
    canal.start_consuming()
except KeyboardInterrupt:
    print("\n[Consumer] - encerrado")
