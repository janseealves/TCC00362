# Apache Kafka

Kafka é um **log distribuído e persistente**: ler uma mensagem não a remove (diferente do RabbitMQ).
O tópico `pedidos` tem 3 partições; a **chave** da mensagem decide a partição (mesma chave = mesma partição = ordem garantida).

## Subir

```bash
cd kafka
docker compose up -d          # broker Kafka (KRaft) em localhost:9092 + UI em http://localhost:8080
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
(cd node-consumer && npm install)
```

UI web: http://localhost:8080 (tópicos, partições, offsets, consumer groups e lag).

## Demos

**1. Tópico e chaves**
```bash
python criar_topico.py        # cria 'pedidos' com 3 partições
python producer.py            # 9 eventos
```
Esperado: `ana` -> partição 0, `carla` -> 1, `eva` -> 2 (sempre a mesma por chave; os offsets crescem por partição).

**2. Offsets por grupo**
```bash
python consumer.py grupo-a    # lê os 9 eventos (Ctrl+C para sair)
python consumer.py grupo-a    # não lê nada: o offset do grupo foi salvo
python producer.py 3
python consumer.py grupo-a    # lê só os 3 novos
```
(O primeiro consumer de um grupo pode demorar alguns segundos para entrar no grupo.)

**3. Replay: outro grupo lê tudo**
```bash
python consumer.py grupo-b    # lê TODAS as mensagens desde o início
```
As mensagens continuam no log depois de lidas. No RabbitMQ, a mensagem consumida some da fila.

**4. Balanceamento no mesmo grupo** (dois terminais)
```bash
python consumer.py grupo-c    # terminal 1
python consumer.py grupo-c    # terminal 2
python producer.py 6          # terminal 3
```
Esperado: cada consumidor recebe partições diferentes (ver `partições atribuídas`) e só vê as mensagens das suas partições.

**5. Interoperabilidade: consumidor Node**
```bash
cd node-consumer
node --no-warnings consumer.js grupo-node    # lê tudo que o Python produziu
```
(`--no-warnings` esconde um aviso inofensivo do kafkajs com Node recente.)

**6. (Opcional) UI**: em http://localhost:8080 abra Topics > pedidos (partições e offsets) e Consumers (lag por grupo).

## Encerrar
```bash
docker compose down -v
```
