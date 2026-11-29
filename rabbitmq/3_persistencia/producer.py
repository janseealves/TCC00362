# Persistência: fila durável + mensagem Persistent sobrevivem ao restart do broker; a transiente não.
# --confirm liga os "publisher confirms": o broker avisa o produtor que recebeu cada mensagem.
# Rodar: python producer.py [--confirm]
import os, sys
import pika

confirmar = "--confirm" in sys.argv

conexao = pika.BlockingConnection(pika.ConnectionParameters(os.getenv("RABBIT_HOST", "localhost")))
canal = conexao.channel()
canal.queue_declare(queue="fila_duravel", durable=True)
canal.queue_declare(queue="fila_transiente", durable=False)
if confirmar:
    canal.confirm_delivery()  # a partir daqui basic_publish espera a confirmação do broker

for i in range(1, 6):
    for fila, modo in [("fila_duravel", pika.DeliveryMode.Persistent), ("fila_transiente", pika.DeliveryMode.Transient)]:
        canal.basic_publish(
            exchange="", routing_key=fila, body=f"mensagem {i}",
            properties=pika.BasicProperties(delivery_mode=modo),
        )  # com confirm_delivery, lança exceção se o broker não confirmar
        print(f"[Producer] - enviou 'mensagem {i}' para {fila} ({modo.name})")
        if confirmar:
            print("[Producer] - confirmada pelo broker")

conexao.close()
