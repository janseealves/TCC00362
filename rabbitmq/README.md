# RabbitMQ

## Preparação

```bash
cd rabbitmq
docker compose up -d                      # sobe o broker (aguarde ficar healthy)
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export PYTHONWARNINGS=ignore::DeprecationWarning   # esconde o aviso do pika sobre BlockingConnection
cd 5_interoperabilidade && npm install && cd ..    # só para o exemplo em Node
```

Painel: http://localhost:15672 (guest / guest). Para encerrar: `docker compose down`.

## 1_roteamento (direct, fanout, topic, headers)

Abra um terminal para o consumer e outro para o producer. Inicie o consumer primeiro.

```bash
cd 1_roteamento
python consumer.py direct error warning   # terminal 1  -> recebe só error e warning
python producer.py direct                 # terminal 2
python consumer.py fanout                 # (abra 2 consumers: ambos recebem tudo)
python consumer.py topic "pedido.*.criado"   # ou "pedido.br.#"
python consumer.py headers formato=pdf tipo=relatorio        # x-match=all: só 1 mensagem
python consumer.py headers formato=pdf tipo=relatorio --any  # x-match=any: 3 mensagens
```

Troque `direct` por `fanout|topic|headers` no producer conforme o consumer. O default exchange (`exchange=""`) aparece em 2_balanceamento, 3_persistencia e 4_prioridade.

## 2_balanceamento (round-robin e ponderado)

Inicie os workers ANTES do producer.

```bash
cd 2_balanceamento
python worker.py A        # terminal 1
python worker.py B        # terminal 2  -> 12 tarefas: 6 / 6
python producer.py 12     # terminal 3
```

Ponderado: `python worker.py A 1` e `python worker.py B 3` -> 3 / 9.

## 3_persistencia (persistente vs transiente, com e sem confirmação)

```bash
cd 3_persistencia
python producer.py --confirm              # com publisher confirms (sem a flag: sem confirmação)
docker compose exec rabbitmq rabbitmqctl list_queues name durable messages   # 5 e 5
docker compose restart rabbitmq           # espere o broker voltar
docker compose exec rabbitmq rabbitmqctl list_queues name durable messages   # só fila_duravel (5)
```

Confirmação do consumidor (rode o producer antes de cada teste):

```bash
python consumer.py fila_duravel           # Ctrl+C na 2ª mensagem: as não confirmadas voltam para a fila
python consumer.py fila_duravel --auto-ack  # Ctrl+C: as mensagens entregues são perdidas
```

Confira o resultado com o `list_queues` acima.

## 4_prioridade

```bash
cd 4_prioridade
python producer.py    # primeiro
python consumer.py    # depois: mensagens saem da prioridade 10 até a 1
```

## 5_interoperabilidade (consumer Node, producer Python)

```bash
cd 5_interoperabilidade
node consumer.js error warning                 # terminal 1
python ../1_roteamento/producer.py direct      # terminal 2
```
