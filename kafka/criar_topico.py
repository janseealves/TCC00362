# Cria o tópico "pedidos" com 3 partições (cada partição é um log ordenado e persistente).
# Rodar: python criar_topico.py
import os
from confluent_kafka.admin import AdminClient, NewTopic

admin = AdminClient({"bootstrap.servers": os.getenv("KAFKA_BROKER", "localhost:9092")})

# create_topics devolve um future por tópico; result() levanta exceção se já existir
for topico, future in admin.create_topics([NewTopic("pedidos", num_partitions=3, replication_factor=1)]).items():
    try:
        future.result()
        print(f"[Admin] - tópico '{topico}' criado")
    except Exception as e:
        print(f"[Admin] - tópico '{topico}' não criado: {e}")

# Lista as partições do tópico
meta = admin.list_topics("pedidos", timeout=10).topics["pedidos"]
print(f"[Admin] - partições de 'pedidos': {sorted(meta.partitions)}")
