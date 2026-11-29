# Roteiro de apresentação — TCC00362

Quatro vídeos, **um por protocolo, até 5 min cada**. A nota é metade teoria e metade demonstração, então cada vídeo alterna: **explica o conceito → mostra o código → roda → aponta no log o que provou**.

Fio condutor de todos os vídeos: **todos usam Python e Node.js conversando entre si**. Isso já prova interoperabilidade sem precisar de uma demo separada.

| Protocolo | Paradigma | Servidor/Broker | Clientes |
|---|---|---|---|
| gRPC | RPC síncrono (chamada de procedimento remoto) | Python | Node |
| REST | Requisição/resposta sobre recursos HTTP | Python (FastAPI) | Node, curl, navegador |
| RabbitMQ | Mensageria (fila, assíncrono, broker "inteligente") | RabbitMQ | Python, Node |
| Kafka | Streaming / log distribuído (broker "simples", consumidor controla) | Kafka | Python, Node |

## Antes de gravar (vale para todos)

- Feche abas e notificações. Aumente a fonte do terminal (16–18 pt).
- Deixe os terminais **já abertos e nomeados** (ex.: "server", "client"), lado a lado.
- Faça as imagens Docker antes (`docker compose build` / `pull`) para não esperar download no vídeo.
- Ensaie uma vez cronometrando. Se passar de 5 min, corte teoria repetida, não a demo.
- Abra o código no editor com os trechos importantes já visíveis.

### Como gerar o .zip de cada protocolo

O enunciado pede um .zip por protocolo, sem `node_modules`/`.venv`:

```bash
cd ~/dev/sandbox/TCC00362 && for p in grpc rest rabbitmq kafka; do git archive --format=zip -o "$p.zip" HEAD "$p"; done
```

> `git archive` só inclui o que está commitado. Faça commit antes de gerar.

---

## 1. gRPC (≈ 5 min)

### O que dizer (teoria)

- **RPC**: o cliente chama uma função como se fosse local (`client.Add(...)`), mas ela executa em outra máquina. O gRPC esconde a rede.
- **Contrato primeiro (IDL)**: o `calculator.proto` define serviço e mensagens. É **independente de linguagem**: dele se gera código Python (`grpc_tools.protoc`, no Dockerfile do server), e o Node carrega o mesmo arquivo em tempo de execução (`proto-loader`). Mesmo contrato → linguagens diferentes conversam.
- **Protocol Buffers**: serialização **binária**, menor e mais rápida que JSON; campos numerados (`a = 1`) permitem evoluir o contrato sem quebrar clientes antigos (foi o que fizemos ao adicionar os streams: `Add`/`Subtract` não mudaram).
- **HTTP/2**: uma única conexão TCP com **multiplexação** (várias chamadas simultâneas na mesma conexão), cabeçalhos comprimidos e **streams**, que é o que torna possível o streaming do gRPC.
- **Os 4 tipos de chamada**, todos implementados (a palavra `stream` no `.proto` decide o tipo):

| Tipo | No `.proto` | Comando | O que acontece |
|---|---|---|---|
| Unária | `Add (MathRequest) returns (MathResponse)` | `add 8 3` | 1 requisição → 1 resposta |
| Server streaming | `Fibonacci (...) returns (stream Number)` | `fibonacci 6` | 1 requisição → servidor envia N termos aos poucos (`yield`) |
| Client streaming | `Sum (stream Number) returns (...)` | `sum 1 2 3 4` | cliente envia N números → 1 resposta (a soma) no final |
| Bidirecional | `RunningAverage (stream Number) returns (stream ...)` | `runningaverage 10 20 30` | os dois lados enviam ao mesmo tempo: cada número enviado gera uma média parcial de volta |

- **Erros padronizados** (status codes como `UNAVAILABLE`, `DEADLINE_EXCEEDED`) e **deadlines** (tempo máximo de uma chamada).

### Roteiro do vídeo

| Tempo | Ação | O que falar/apontar |
|---|---|---|
| 0:00 | Mostrar `calculator.proto` | "Contrato único, com os 4 tipos de chamada. A palavra `stream` define quem envia vários." |
| 0:40 | Mostrar `server/Dockerfile` (linha do `protoc`) e `server.py` | "Código Python gerado do contrato. Pool de 4 threads. Nos streams: `yield` envia aos poucos, `request_iterator` recebe aos poucos." |
| 1:20 | Mostrar `client/client.js` | "Node lê o **mesmo** `.proto`. Unária usa callback; streams usam `call.write`/`call.end` para enviar e `on('data')` para receber." |
| 1:50 | Terminal 1: subir o server · Terminal 2: abrir o client | Lista de métodos descoberta pelo contrato. |
| 2:00 | `add 8 3` | **Unária**: resultado imediato; log `[Server]` no outro terminal. |
| 2:15 | `subtract 10 4` e **logo em seguida** `add 1 1` | O `add` responde antes do `subtract` (que demora 5 s): cliente **não bloqueia** e servidor atende em **threads diferentes** (`[ThreadPoolExecutor-...]` no log), na mesma conexão HTTP/2 (multiplexação). |
| 2:50 | `fibonacci 8` | **Server streaming**: os termos chegam um a um, a cada 0,5 s, sem esperar o fim. |
| 3:15 | `sum 1 2 3 4` | **Client streaming**: o servidor loga cada número recebido, e só no fim volta **uma** resposta: `Soma: 10`. |
| 3:40 | `runningaverage 10 20 30` | **Bidirecional**: envio e recebimento intercalados (`Enviando 10` → `Média parcial 10` → `Enviando 20` → `15`...). |
| 4:10 | Parar o server (Ctrl+C no terminal 1) e fazer `add 1 2` | Erro `UNAVAILABLE` (`No connection established`): erro padronizado do gRPC. |
| 4:30 | Fechamento | Vantagens: contrato forte, binário eficiente, multi-linguagem, HTTP/2 com streaming. Desvantagem: não é legível no navegador/curl como o REST. |

> Rode um comando de stream por vez no vídeo. Se disparar vários seguidos, as linhas se misturam (o cliente não bloqueia, então todos rodam em paralelo). Isso também prova a assincronia, mas fica confuso de narrar.

O `--build` garante que o cliente com os comandos novos seja reconstruído (ele fica no profile `cli`, então um `build` comum não o atualiza):

```bash
cd ~/dev/sandbox/TCC00362/grpc && docker compose up --build server
```

```bash
cd ~/dev/sandbox/TCC00362/grpc && docker compose run --build --rm client
```

Para encerrar tudo, incluindo o container do client:

```bash
cd ~/dev/sandbox/TCC00362/grpc && docker compose --profile cli down --remove-orphans
```

### Perguntas prováveis

- *Por que o Python precisa gerar código e o Node não?* — Python usa stubs gerados (tipagem, performance); o `proto-loader` do Node monta os stubs dinamicamente. Ambos seguem o mesmo contrato.
- *gRPC vs REST?* — gRPC: contrato estrito, binário, HTTP/2, streaming, ótimo entre microsserviços. REST: JSON legível, funciona em qualquer navegador/curl, cacheável, mais simples de expor publicamente.
- *É síncrono ou assíncrono?* — O modelo é requisição/resposta, mas a chamada no Node é não-bloqueante (callback/eventos). Diferente de mensageria, servidor e cliente precisam estar no ar **ao mesmo tempo** (acoplamento temporal).
- *Streaming não seria o mesmo que chamar várias vezes?* — Não: é **uma única chamada** (um stream HTTP/2) que fica aberta. Evita o custo de várias requisições e permite começar a processar antes de tudo chegar (ex.: Fibonacci mostra o 1º termo enquanto calcula os outros).
- *Quando usar cada tipo?* — Server streaming: feed de notícias, progresso de tarefa, download em partes. Client streaming: upload de arquivo, envio de leituras de sensor. Bidirecional: chat, jogos, cotações em tempo real.

---

## 2. REST (≈ 4 min)

### O que dizer (teoria)

- **REST é um estilo arquitetural**, não um protocolo: usa HTTP como está.
- **Recursos** identificados por URL (`/tarefas`, `/tarefas/1`), manipulados por **verbos HTTP**: GET (ler), POST (criar), PUT (substituir), DELETE (remover).
- **Códigos de status** comunicam o resultado: 200 OK, 201 Created (+ header `Location`), 204 No Content, 404 Not Found, 422 dado inválido.
- **Stateless**: o servidor não guarda sessão; cada requisição traz tudo que precisa. Isso facilita **escalar horizontalmente** (qualquer réplica atende qualquer requisição).
- **Representação** em JSON (texto, legível). **Interface uniforme**: qualquer cliente HTTP funciona — Node, curl, navegador — sem gerar código.
- GET é **seguro e idempotente** (pode ser cacheado); PUT e DELETE são idempotentes; POST não é.
- OpenAPI/Swagger: documentação gerada do código (`/docs`).

### Roteiro do vídeo

| Tempo | Ação | O que falar/apontar |
|---|---|---|
| 0:00 | Teoria rápida (recursos, verbos, status, stateless) | Use a tabela de rotas do `server.py`. |
| 0:50 | Mostrar `server/server.py` | Cada rota = verbo + URL. `status_code=201`, `HTTPException(404)`. Dados em memória. |
| 1:30 | Terminal 1: `docker compose up --build server` | |
| 1:40 | Terminal 2: `docker compose run --rm client` | Passo a passo: 201 + Location, 200, 204, 404, 422. Apontar no terminal 1 o log de cada requisição. |
| 2:40 | `curl -i` em um GET e um POST | Mesmo servidor, outro cliente, sem código gerado: **interoperabilidade**. Mostrar headers HTTP. |
| 3:20 | Navegador em `http://localhost:8000/docs` | Documentação OpenAPI automática; executar um GET pelo "Try it out". |
| 3:50 | Fechamento | Simples, universal, cacheável, stateless. Contra: JSON é mais verboso que protobuf, sem contrato forte por padrão, sem streaming nativo. |

```bash
cd ~/dev/sandbox/TCC00362/rest && docker compose up --build server
```

```bash
cd ~/dev/sandbox/TCC00362/rest && docker compose run --rm client
```

```bash
curl -i localhost:8000/tarefas
```

```bash
curl -i -X POST localhost:8000/tarefas -H 'Content-Type: application/json' -d '{"titulo":"gravar video"}'
```

### Perguntas prováveis

- *PUT vs POST?* — POST cria (servidor escolhe o id, não idempotente). PUT substitui um recurso já identificado (idempotente: repetir dá o mesmo resultado).
- *Onde está o "stateless" no código?* — Não há sessão/login/cookie: cada requisição é independente. (Os dados em memória são o **estado do recurso**, não da sessão do cliente; num sistema real ficariam num banco.)
- *Por que 422 e não 400?* — 422 = requisição bem formada, mas o conteúdo não passa na validação (FastAPI/Pydantic retorna isso automaticamente).

---

## 3. RabbitMQ (≈ 5 min — o mais denso, ensaie)

### O que dizer (teoria)

- **Middleware orientado a mensagens (MOM)**: produtor e consumidor não se conhecem e **não precisam estar no ar ao mesmo tempo** (desacoplamento no tempo e no espaço). Protocolo **AMQP**.
- Fluxo: **producer → exchange → (binding) → fila → consumer**. O producer nunca publica direto na fila; a **exchange decide o roteamento**.
- **Tipos de exchange**:
  - **direct**: routing key exata (`error` só vai para quem fez bind em `error`).
  - **fanout**: broadcast para todas as filas ligadas, ignora a chave.
  - **topic**: padrões com `*` (uma palavra) e `#` (zero ou mais palavras).
  - **headers**: roteia pelos headers da mensagem; `x-match=all` (todos batem) ou `any` (algum bate).
  - **default** (`""`): direct implícita, routing key = nome da fila (usada no balanceamento).
- **Balanceamento**: vários consumidores na mesma fila → RabbitMQ entrega em **round-robin**. **Ponderado**: o worker com peso 3 registra 3 consumidores, então recebe 3 de cada 4 mensagens.
- **Persistência**: fila **durável** + mensagem **persistente** sobrevivem a restart do broker. Fila/mensagem **transiente** ficam só em memória (mais rápidas, se perdem).
- **Confirmação**: dois lados.
  - Consumidor → broker: **ack manual** (só remove da fila depois de processar; se o consumidor cair, a mensagem volta) vs **auto-ack** (removida na entrega; se cair, perdeu).
  - Broker → produtor: **publisher confirms** (`confirm_delivery`), o broker confirma que recebeu.
- **Prioridade**: fila com `x-max-priority`; mensagens de maior prioridade são entregues primeiro.

### Preparação

```bash
cd ~/dev/sandbox/TCC00362/rabbitmq && docker compose up -d
```

```bash
cd ~/dev/sandbox/TCC00362/rabbitmq && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && (cd 5_interoperabilidade && npm install)
```

Em cada terminal novo, dentro de `rabbitmq/`:

```bash
source .venv/bin/activate && export PYTHONWARNINGS=ignore::DeprecationWarning
```

(O `export` esconde um aviso do pika que poluiria o vídeo.) Deixe o painel aberto em http://localhost:15672 (guest/guest), aba **Queues**. Todos os comandos abaixo partem da pasta `rabbitmq/`.

Comando para conferir as filas (persistência e ack):

```bash
docker compose exec rabbitmq rabbitmqctl list_queues name durable messages
```

Depois do `docker compose restart rabbitmq`, espere uns 5 s antes de rodar scripts: o broker demora um pouco para voltar a aceitar conexões.

### Roteiro do vídeo

| Tempo | Demo | Comandos e o que apontar |
|---|---|---|
| 0:00 | Teoria: exchange → binding → fila | 30 s, com o painel aberto. |
| 0:30 | **direct** | T1: `python 1_roteamento/consumer.py direct error` · T2: `python 1_roteamento/consumer.py direct info warning` · T3: `python 1_roteamento/producer.py direct`. Cada consumidor só recebe as chaves que pediu. |
| 1:00 | **topic** | T1: `python 1_roteamento/consumer.py topic "pedido.*.criado"` · T2: `python 1_roteamento/consumer.py topic "pedido.br.#"` · T3: `python 1_roteamento/producer.py topic`. `pedido.br.criado` chega nos dois; `pagamento...` em nenhum. Explicar `*` (1 palavra) vs `#` (0 ou mais). |
| 1:25 | **fanout** e **headers** | Dois `python 1_roteamento/consumer.py fanout` + `producer.py fanout` → ambos recebem tudo. `consumer.py headers formato=pdf tipo=relatorio` (all: 1 msg) vs `... --any` (3 msgs) + `producer.py headers`. |
| 1:50 | **Interoperabilidade** | T1: `node 5_interoperabilidade/consumer.js error warning` · T2: `python 1_roteamento/producer.py direct`. Node recebe o que o Python publicou (mesmo protocolo AMQP). |
| 2:10 | **Round-robin** | T1: `python 2_balanceamento/worker.py A` · T2: `python 2_balanceamento/worker.py B` · T3: `python 2_balanceamento/producer.py 12` → 6/6 alternado (olhe o `total`). |
| 2:35 | **Ponderado** | Ctrl+C nos workers. T1: `python 2_balanceamento/worker.py A 1` · T2: `python 2_balanceamento/worker.py B 3` · T3: `python 2_balanceamento/producer.py 12` → A=3, B=9. |
| 3:00 | **Persistente vs transiente** | `python 3_persistencia/producer.py --confirm` (cada envio "confirmada pelo broker" = publisher confirm) → `list_queues` (5 e 5) → `docker compose restart rabbitmq` → `list_queues`: só `fila_duravel` sobreviveu, com 5. |
| 3:40 | **Ack manual vs auto-ack** | `python 3_persistencia/consumer.py fila_duravel` → Ctrl+C durante a 2ª mensagem → `list_queues`: 4 (só a 1ª, com ack, saiu; a 2ª voltou). Depois `python 3_persistencia/consumer.py fila_duravel --auto-ack` → Ctrl+C → `list_queues`: 0, as não processadas foram **perdidas**. |
| 4:20 | **Prioridade** | `python 4_prioridade/producer.py` (ordem 3, 9, 1, 7...) → **depois** `python 4_prioridade/consumer.py` → sai 10, 9, 8, 7... |
| 4:45 | Fechamento | Desacoplamento, roteamento flexível, garantias de entrega configuráveis. |

> Os comandos exatos e a saída esperada de cada demo estão em `rabbitmq/README.md`. Se o tempo apertar, mostre fanout/headers rapidamente e gaste o tempo em balanceamento, persistência e ack, que o enunciado pede explicitamente.

### Perguntas prováveis

- *Por que o worker precisa subir antes do producer no balanceamento?* — O RabbitMQ distribui no momento em que a mensagem chega, entre os consumidores conectados. Se só um estiver conectado, ele leva tudo.
- *Por que a prioridade só funciona com o consumidor subindo depois?* — Se o consumidor já está esperando, cada mensagem é entregue assim que chega e não há fila para reordenar.
- *Durável basta?* — Não. A **fila** durável sobrevive, mas a **mensagem** precisa ser persistente (`delivery_mode=2`). Os dois juntos.
- *Round-robin ponderado é nativo?* — Não existe parâmetro "peso"; o round-robin é por **consumidor**, então peso = número de consumidores. Alternativa: `prefetch` (fair dispatch) entrega mais para quem termina mais rápido.

---

## 4. Apache Kafka (≈ 5 min)

### O que dizer (teoria)

- Kafka é uma **plataforma de streaming baseada em log distribuído**. Cada tópico é dividido em **partições**; cada partição é um **log append-only** onde cada mensagem tem um **offset**.
- **Ler não apaga**: mensagens ficam retidas por tempo/tamanho configurado. Qualquer consumidor pode **reler** (replay).
- **Chave → partição**: mesma chave cai sempre na mesma partição → **ordem garantida por chave** (ex.: todos os pedidos da "ana" em ordem).
- **Consumer groups**: dentro de um grupo, cada partição vai para **um** consumidor (balanceamento; máximo de paralelismo = nº de partições). Grupos diferentes recebem **tudo** (pub/sub).
- **Offset é do consumidor**: o grupo registra até onde leu; reiniciando, continua de onde parou.
- Escala horizontal: partições distribuídas entre brokers, com replicação (aqui usamos 1 broker, modo KRaft, sem ZooKeeper).

### Kafka × RabbitMQ (o enunciado pede explicitamente)

| | RabbitMQ | Kafka |
|---|---|---|
| Modelo | Fila de mensagens (broker inteligente, consumidor simples) | Log distribuído (broker simples, consumidor inteligente) |
| Depois de consumir | Mensagem **removida** (após ack) | Mensagem **fica**; pode ser relida |
| Entrega | Broker **empurra** (push) para o consumidor | Consumidor **puxa** (poll) |
| Roteamento | Rico: direct, topic, fanout, headers | Simples: tópico + partição (por chave) |
| Ordem | Por fila | Por partição (por chave) |
| Balanceamento | Round-robin entre consumidores da fila | Partições divididas entre consumidores do grupo |
| Prioridade | Sim (`x-max-priority`) | Não |
| Ponto forte | Tarefas, RPC assíncrono, roteamento complexo, baixa latência | Alto volume, event sourcing, replay, analytics, integração entre sistemas |

Frase de efeito: **"No RabbitMQ a mensagem é uma tarefa a ser feita; no Kafka é um fato que aconteceu e fica registrado."**

### Preparação

```bash
cd ~/dev/sandbox/TCC00362/kafka && docker compose up -d
```

```bash
cd ~/dev/sandbox/TCC00362/kafka && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && (cd node-consumer && npm install)
```

Deixe a UI aberta em http://localhost:8080. Em cada terminal novo: `source .venv/bin/activate`. Rode um consumidor qualquer uma vez antes de gravar: o primeiro join de grupo após subir o broker demora alguns segundos.

Para repetir a demo do zero (offsets e mensagens limpos): `docker compose down -v && docker compose up -d`.

### Roteiro do vídeo

| Tempo | Demo | Comandos e o que apontar |
|---|---|---|
| 0:00 | Teoria: tópico, partição, offset, grupo | Desenhe/mostre na UI o tópico com 3 partições. |
| 0:50 | Criar tópico e produzir | `python criar_topico.py` · `python producer.py` → **mesma chave sempre na mesma partição** (`ana`→0, `carla`→1, `eva`→2); offsets crescendo por partição. Note que as confirmações chegam fora da ordem global: **a ordem só é garantida dentro da partição**. |
| 1:30 | Offset por grupo | `python consumer.py grupo-a` lê os 9 → Ctrl+C → roda de novo: **não lê nada** (offset salvo) → `producer.py 3` → lê só os novos. |
| 2:20 | **Replay** (diferença-chave) | `python consumer.py grupo-b` → lê **tudo desde o início**. "No RabbitMQ essas mensagens já teriam sido apagadas." |
| 2:50 | Consumer group dividindo partições | Dois terminais com `consumer.py grupo-c` → cada um mostra partições diferentes no log de atribuição → `producer.py` → mensagens divididas. Ctrl+C em um → rebalanceamento, o outro assume tudo. |
| 3:50 | Interoperabilidade | `cd node-consumer && node --no-warnings consumer.js grupo-node` lê o que o Python produziu. |
| 4:10 | UI | Grupos, offsets e lag por partição. |
| 4:30 | Fechamento | Tabela Kafka × RabbitMQ. |

### Perguntas prováveis

- *E se eu tiver 4 consumidores no grupo e 3 partições?* — Um fica ocioso. Paralelismo máximo = nº de partições.
- *Kafka garante ordem?* — Só dentro da partição. Por isso usamos chave: mesma chave → mesma partição → ordem garantida para aquela chave.
- *Quando a mensagem é apagada?* — Pela política de retenção (tempo, ex. 7 dias, ou tamanho), não pelo consumo.
- *Por que não precisa de ZooKeeper?* — Desde o Kafka 3.3+ o modo **KRaft** gerencia os metadados no próprio Kafka (Raft); o 4.x removeu o ZooKeeper.

---

## Resumo para a conclusão (se for falar dos quatro juntos)

- **Síncrono / requisição-resposta** (gRPC, REST): cliente espera resposta, os dois lados precisam estar ativos. gRPC = performance e contrato; REST = simplicidade e universalidade.
- **Assíncrono / mensageria** (RabbitMQ, Kafka): desacoplamento no tempo, tolerância a falhas, buffer de carga. RabbitMQ = roteamento e garantias por mensagem; Kafka = log durável, replay e volume.
- **Interoperabilidade** em todos: Python e Node falando o mesmo protocolo/contrato.
