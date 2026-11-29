# Roteamento: o consumidor cria uma fila exclusiva (nome automático, some ao desconectar)
# e faz o "bind" dela na exchange; só recebe o que casar com o bind.
# Rodar: python consumer.py direct error warning | fanout | topic "pedido.*.criado" | headers formato=pdf [--any]
import os, sys
import pika

tipo = sys.argv[1]
args = sys.argv[2:]

conexao = pika.BlockingConnection(pika.ConnectionParameters(os.getenv("RABBIT_HOST", "localhost")))
canal = conexao.channel()

EXCHANGES = {"direct": "logs_direct", "fanout": "avisos_fanout", "topic": "pedidos_topic", "headers": "docs_headers"}
exchange = EXCHANGES[tipo]
canal.exchange_declare(exchange=exchange, exchange_type=tipo)

fila = canal.queue_declare(queue="", exclusive=True).method.queue  # nome gerado pelo broker

if tipo == "direct" or tipo == "topic":
    for chave in args:  # direct: chave exata; topic: padrão (* = 1 palavra, # = 0 ou mais)
        canal.queue_bind(queue=fila, exchange=exchange, routing_key=chave)
elif tipo == "fanout":
    canal.queue_bind(queue=fila, exchange=exchange)  # sem chave: recebe tudo
elif tipo == "headers":
    x_match = "any" if "--any" in args else "all"  # all: todos os pares devem casar; any: basta um
    pares = dict(a.split("=") for a in args if a != "--any")
    canal.queue_bind(queue=fila, exchange=exchange, arguments={"x-match": x_match, **pares})


def ao_receber(canal, metodo, props, corpo):
    print(f"[Consumer] - chave={metodo.routing_key!r} headers={props.headers} corpo={corpo.decode()!r}")


canal.basic_consume(queue=fila, on_message_callback=ao_receber, auto_ack=True)
print(f"[Consumer] - ({tipo}) aguardando mensagens. Ctrl+C para sair")
try:
    canal.start_consuming()
except KeyboardInterrupt:
    print("\n[Consumer] - encerrado")
