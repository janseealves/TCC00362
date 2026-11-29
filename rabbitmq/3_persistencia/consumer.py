# Confirmação de recebimento: com ack manual, o broker só apaga a mensagem após o ack;
# se o consumidor morrer antes, ela volta para a fila. Com --auto-ack ela é apagada ao ser entregue.
# Obs.: com auto_ack o prefetch não limita nada, o broker entrega tudo de uma vez (e isso é o que
# faz as mensagens se perderem no Ctrl+C). Demo: dê Ctrl+C no meio e veja a fila com list_queues.
# Rodar: python consumer.py fila_duravel [--auto-ack]
import os, sys, time
import pika

fila = sys.argv[1]
auto_ack = "--auto-ack" in sys.argv

conexao = pika.BlockingConnection(pika.ConnectionParameters(os.getenv("RABBIT_HOST", "localhost")))
canal = conexao.channel()
canal.queue_declare(queue=fila, durable=(fila == "fila_duravel"))
canal.basic_qos(prefetch_count=1)  # uma mensagem por vez (só vale com ack manual)


def ao_receber(canal, metodo, props, corpo):
    print(f"[Consumer] - recebeu {corpo.decode()!r}, processando (2s)...")
    time.sleep(2)
    if not auto_ack:
        canal.basic_ack(delivery_tag=metodo.delivery_tag)
        print("[Consumer] - ack enviado")


canal.basic_consume(queue=fila, on_message_callback=ao_receber, auto_ack=auto_ack)
print(f"[Consumer] - consumindo {fila} ({'auto-ack' if auto_ack else 'ack manual'}). Ctrl+C para sair")
try:
    canal.start_consuming()
except KeyboardInterrupt:
    print("\n[Consumer] - interrompido")
