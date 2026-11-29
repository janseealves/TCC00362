# Roteamento: o produtor publica numa EXCHANGE, que decide para quais filas a mensagem vai.
# Tipos: direct (chave exata), fanout (todas as filas), topic (padrão com * e #), headers (cabeçalhos).
# (Publicar com exchange="" usa o "default exchange": roteia direto para a fila com nome = routing_key.)
# Rodar: python producer.py direct|fanout|topic|headers
import os, sys
import pika

tipo = sys.argv[1]

# Para cada tipo: nome da exchange e lista de (routing_key, headers, corpo)
EXEMPLOS = {
    "direct": ("logs_direct", [
        ("info", None, "servidor iniciado"),
        ("warning", None, "disco quase cheio"),
        ("error", None, "falha ao conectar no banco"),
    ]),
    "fanout": ("avisos_fanout", [
        ("", None, "manutenção às 22h"),
        ("", None, "nova versão disponível"),
        ("", None, "feriado amanhã"),
    ]),
    "topic": ("pedidos_topic", [
        ("pedido.br.criado", None, "pedido 1 criado no Brasil"),
        ("pedido.us.criado", None, "pedido 2 criado nos EUA"),
        ("pedido.br.cancelado", None, "pedido 3 cancelado no Brasil"),
        ("pagamento.br.aprovado", None, "pagamento 1 aprovado no Brasil"),
    ]),
    "headers": ("docs_headers", [
        ("", {"formato": "pdf", "tipo": "relatorio"}, "relatório mensal em PDF"),
        ("", {"formato": "csv", "tipo": "relatorio"}, "relatório mensal em CSV"),
        ("", {"formato": "pdf", "tipo": "nota"}, "nota fiscal em PDF"),
        ("", {"formato": "csv", "tipo": "nota"}, "nota fiscal em CSV"),
    ]),
}

exchange, mensagens = EXEMPLOS[tipo]

conexao = pika.BlockingConnection(pika.ConnectionParameters(os.getenv("RABBIT_HOST", "localhost")))
canal = conexao.channel()
canal.exchange_declare(exchange=exchange, exchange_type=tipo)

for chave, headers, corpo in mensagens:
    canal.basic_publish(
        exchange=exchange,
        routing_key=chave,
        body=corpo,
        properties=pika.BasicProperties(headers=headers),
    )
    print(f"[Producer] - ({exchange}) chave={chave!r} headers={headers} corpo={corpo!r}")

conexao.close()
