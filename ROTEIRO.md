# Roteiro de apresentação — TCC00362

**Base teórica**
- **Slides da Aula 06 – Comunicação** (citados como "slide N")
- **Livro:** Van Steen & Tanenbaum, *Distributed Systems* (3ª ed.), cap. 4, seções 4.1.2, 4.2 e 4.3, a bibliografia do slide 82 (citado como "p. N", a página do livro)
- **Lista de Exercícios – Comunicação:** respostas no [Apêndice](#apêndice--lista-de-exercícios-respostas-curtas-ligadas-ao-trabalho)

Para cada método de comunicação, este roteiro traz:

1. **Definição**, de acordo com o material
2. **Característica principal**, a ideia que diferencia esse método dos outros
3. **Pontos fortes**
4. **Onde está no código**: conceito → `arquivo:linha`
5. **Roteiro do vídeo**, com até 5 min

> **Atenção.** O material cobre **RPC** (gRPC) e **MOM / AMQP / RabbitMQ** em detalhe. **REST** só aparece citado (slide 20) e **Kafka** não aparece. Para esses dois, a definição vem de fora (está marcada assim) e a classificação usa os conceitos do material. Deixar essa diferença clara no vídeo mostra domínio.

---

## 0. Conceitos-base (valem para os quatro vídeos)

### Tipos de comunicação (slide 4)

| Conceito | Definição (material) | Fonte |
|---|---|---|
| **Persistente** | O middleware **armazena** a mensagem pelo tempo que for preciso até entregá-la. O remetente não precisa continuar executando, e o receptor não precisa estar executando no envio. Exemplo: caixa de correio. | slide 5 · p. 172 |
| **Transiente** | A mensagem só fica armazenada enquanto remetente **e** receptor estão executando. Se não der para entregar, ela é **descartada**. Os serviços da camada de transporte costumam ser transientes. | slide 6 · p. 172–173 |
| **Síncrona** | O remetente usa chamada **bloqueante** até o receptor confirmar. O receptor bloqueia até a mensagem chegar. **Os dois precisam estar ativos ao mesmo tempo.** Em requisição-resposta, o cliente bloqueia no envio e no recebimento da resposta. | slide 7 · p. 173 |
| **Assíncrona** | O remetente **continua logo após submeter** a mensagem (envio não bloqueante), e ela fica armazenada temporariamente. Em requisição-resposta, o cliente recebe a resposta de forma **não bloqueante**. Isso **oculta a latência** da comunicação. | slides 8–9 · p. 173 |
| **3 pontos de sincronização** | O remetente pode esperar: (1) o middleware aceitar a mensagem, (2) a mensagem ser entregue, (3) o receptor processar e responder. | p. 173 (Fig. 4.4) |
| **Confiável × não confiável** | Confiável: há garantia de entrega e os dados não chegam corrompidos. Não confiável: sem garantia, e os dados podem chegar corrompidos. | slide 10 |
| **Discreta × fluxo** | Discreta: cada mensagem é uma unidade completa de informação. Fluxo: várias mensagens **relacionadas pela ordem** ou pela relação temporal, com restrição de tempo (áudio, vídeo) ou sem (arquivo). | slide 11 |
| **Combinações típicas** | *Persistente + síncrona na submissão* corresponde às **filas de mensagens**. *Transiente + síncrona após o processamento* corresponde ao **RPC**. | p. 173 |
| **Sockets** | Ponto final de comunicação. TCP é orientado a conexão, UDP é sem conexão. Segue o paradigma cliente-servidor e é **transiente**. | slides 26–28 · p. 193–195 |
| **Servidor iterativo × concorrente** | O iterativo trata uma conexão por vez. O concorrente delega cada troca de mensagens a uma **thread** e volta a aceitar novas conexões. | slide 31 |

### Classificação dos quatro trabalhos (fala de abertura)

| | Persistente? | Síncrona? | Confiável? | Discreta / fluxo | Onde no material |
|---|---|---|---|---|---|
| **gRPC** | transiente | síncrona (ponto 3). O cliente Node usa a variação **assíncrona com callback** | sim (TCP/HTTP2) | discreta (unária) **e fluxo** (streams) | RPC: slides 12–24 · p. 173–193 |
| **REST** | transiente | síncrona (ponto 3), requisição-resposta | sim (TCP) | discreta | citado no slide 20. Requisição-resposta: slides 7 e 37 |
| **RabbitMQ** | **persistente** (configurável) | assíncrona, ou síncrona no ponto 1 com *publisher confirms* | sim (ack ponta a ponta) | discreta | MOM / AMQP / RabbitMQ: slides 53–81 · p. 206–221 |
| **Kafka** | **persistente** (log retido) | assíncrona, com confirmação opcional | sim (ack do broker) | **fluxo** de eventos ordenados por partição | não está no material. Classificado como MOM *publish-subscribe* (slide 65 · p. 211) |

---

## Antes de gravar (vale para todos)

- Feche abas e notificações. Aumente a fonte do terminal (16–18 pt).
- Deixe os terminais **já abertos e nomeados**, lado a lado.
- Faça as imagens antes (`docker compose build` / `pull`).
- Abra no editor os arquivos da tabela **"Onde está no código"**, já nas linhas certas.
- Ensaie cronometrando. Se passar de 5 min, corte teoria repetida, não a demo.

### Como gerar o .zip de cada protocolo

```bash
cd ~/dev/sandbox/TCC00362 && for p in grpc rest rabbitmq kafka; do git archive --format=zip -o "$p.zip" HEAD "$p"; done
```

> `git archive` só inclui o que está commitado. Faça commit antes de gerar.

---

## 1. gRPC: Chamada de Procedimento Remoto (RPC)

### Definição

- **RPC:** "permite a processos chamar procedimentos localizados em outras máquinas" (Birrell & Nelson, 1984, slide 12).
  - A máquina A chama um procedimento da máquina B.
  - O processo A fica **suspenso** enquanto o procedimento executa em B.
  - Os dados vão nos parâmetros e voltam no resultado.
  - **Nenhuma troca de mensagens fica visível ao programador** (slide 12 · p. 173–174).
- **gRPC (fora do material):** framework de RPC do Google. Usa **Protocol Buffers** como IDL/serialização e **HTTP/2** como transporte. O slide 20 o cita como um dos "novos frameworks de RPC que disputam espaço com REST".

### Característica principal

**Transparência de acesso por meio de stubs** (slide 13 · p. 175–176):
- o **stub do cliente** empacota os parâmetros numa mensagem e envia;
- o **stub do servidor** desempacota, chama o procedimento e devolve o resultado.

A RPC surgiu para dar a transparência que `send`/`receive` não oferecem (slide 12).

### Pontos fortes

- **Transparência:** chamar `client.Add(...)` parece uma chamada local (slides 12–13).
- **IDL gera os stubs para várias linguagens.** Cliente e servidor podem estar em linguagens diferentes, e a IDL simplifica aplicações cliente-servidor (slide 23 · p. 184). Aqui: **cliente Node, servidor Python**.
- **Formato de mensagem e tipos combinados** (inteiro em complemento de dois, float IEEE 754, *endianness*) resolvem a heterogeneidade das máquinas (slides 20, 22 · p. 179, 183). É o papel do Protocol Buffers.
- **Variação assíncrona:** o cliente não fica parado; a resposta chega por **callback** (slides 18–19 · p. 185–187).
- Fora do material: HTTP/2 multiplexa várias chamadas numa conexão e permite **fluxo** (streaming).

### Onde está no código

| Conceito | Onde | Fonte |
|---|---|---|
| **IDL**: interface do serviço e das mensagens | `grpc/calculator.proto:5-35` | slide 23 · p. 184 |
| **Compilador de IDL gera os stubs** | `grpc/server/Dockerfile:12` (`protoc`) | slide 24 (Fig. 4.16) |
| **Stub do servidor** | `grpc/server/calculator_pb2_grpc.py:64` (`CalculatorServicer`); registrado em `grpc/server/server.py:54` | slide 15 |
| **Stub do cliente** (Python) | `grpc/server/calculator_pb2_grpc.py:28` (`CalculatorStub`) | slide 14 |
| **Stub do cliente** (Node, gerado em execução a partir do mesmo `.proto`) | `grpc/client/client.js:8-12` | slide 23 (stubs para diversas linguagens) |
| **Empacotar / desempacotar parâmetros** (marshaling) | `grpc/server/calculator_pb2_grpc.py:39-40` (`SerializeToString` / `FromString`) | slides 13, 22 · p. 178 |
| **Tipos combinados entre os lados** (sem ponteiros: só valores) | `grpc/calculator.proto:20-35` (`double`, `int32`) | slides 21–22 |
| **Binding** (máquina + porta) | cliente `grpc/client/client.js:11`; servidor `grpc/server/server.py:55` | p. 191 |
| **O procedimento remoto** (etapas 5–6) | `grpc/server/server.py:12` (`Add`) | slide 16 |
| **A chamada** (etapa 1) | `grpc/client/client.js:84` | slide 16 |
| **RPC assíncrona com callback** | `grpc/client/client.js:84-89` (callback + `return rl.prompt()`, que não espera) | slides 18–19 |
| **Servidor concorrente** (thread por requisição) | `grpc/server/server.py:53` (pool de 4 threads); demora simulada em `:19` | slide 31 |
| **Comunicação em fluxo** (streams) | `.proto:11,14,17`; servidor `server.py:25-51` (`yield` / `request_iterator`); cliente `client.js:28-57` | slide 11 |

**Discreta × fluxo no gRPC** (slide 11; a palavra `stream` no `.proto` decide):

| Tipo gRPC | Granularidade | Comando | O que acontece |
|---|---|---|---|
| Unária (RPC clássica) | **discreta** | `add 8 3` | 1 mensagem → 1 resposta |
| Server streaming | **fluxo** servidor → cliente | `fibonacci 6` | termos ordenados, chegando aos poucos |
| Client streaming | **fluxo** cliente → servidor | `sum 1 2 3 4` | N mensagens → 1 resposta no fim |
| Bidirecional | **fluxo** nos dois sentidos | `runningaverage 10 20 30` | os dois lados enviam ao mesmo tempo |

### Roteiro do vídeo (≈ 5 min)

| Tempo | Ação | O que falar/apontar |
|---|---|---|
| 0:00 | Abertura | "RPC: chamar procedimento em outra máquina como se fosse local (Birrell & Nelson). É **transiente e síncrona** (slide 7 · p. 173). A transparência vem dos **stubs**." |
| 0:30 | `calculator.proto` | "Esta é a **IDL** (slide 23). Ela define a interface e os tipos dos dois lados. A palavra `stream` define comunicação em **fluxo** (slide 11)." |
| 1:00 | `Dockerfile:12` e `calculator_pb2_grpc.py:28,64` | "O compilador de IDL gera o **stub do cliente** e o do **servidor** (slide 24). `SerializeToString` empacota os parâmetros na mensagem." |
| 1:30 | `client.js:8-12` | "O Node lê o **mesmo** contrato. Cliente e servidor em linguagens diferentes (slide 23)." |
| 1:50 | T1: subir o server · T2: abrir o client | |
| 2:00 | `add 8 3` | Mostrar as **10 etapas** (slide 16) acontecendo: chamada, log `[Server]`, resultado. |
| 2:15 | `subtract 10 4` e **logo em seguida** `add 1 1` | O `add` volta antes. "**RPC assíncrona com callback** (slides 18–19): o cliente não bloqueia. **Servidor concorrente** (slide 31): cada chamada numa thread." |
| 2:50 | `fibonacci 8` | **Fluxo**: mensagens relacionadas pela ordem (slide 11). |
| 3:15 | `sum 1 2 3 4` | Fluxo cliente → servidor, uma resposta só. |
| 3:40 | `runningaverage 10 20 30` | Fluxo nos dois sentidos ao mesmo tempo. |
| 4:10 | Ctrl+C no server e `add 1 2` | `UNAVAILABLE`. "**Transiente** (slide 6): se o servidor não está, não há onde guardar a mensagem." |
| 4:30 | Fechamento | Pontos fortes: transparência, IDL, multi-linguagem. **Dificuldades** (slide 20): espaços de endereço diferentes, falhas independentes. Hoje o gRPC disputa espaço com o REST. |

O `--build` garante que o cliente com os comandos novos seja reconstruído (ele fica no profile `cli`):

```bash
cd ~/dev/sandbox/TCC00362/grpc && docker compose up --build server
```

```bash
cd ~/dev/sandbox/TCC00362/grpc && docker compose run --build --rm client
```

```bash
cd ~/dev/sandbox/TCC00362/grpc && docker compose --profile cli down --remove-orphans
```

> Rode um comando de stream por vez. Se disparar vários seguidos, as linhas se misturam, porque todos rodam em paralelo.

### Perguntas prováveis

- *Quais as etapas da RPC?* As 10 do slide 16: o cliente chama o stub → o stub monta a mensagem → o SO envia → o SO remoto entrega ao stub do servidor → o stub desempacota e chama → o servidor executa e retorna → o stub empacota → o SO envia de volta → o stub do cliente recebe → desempacota e retorna.
- *Onde a síncrona e a assíncrona diferem?* Na síncrona, o cliente espera **até a etapa 10** (slide 17). Na assíncrona, o servidor **confirma o recebimento logo** e o cliente segue. O resultado chega depois por **callback** (slides 18–19). Se o cliente nem espera essa confirmação, é **RPC de uma via** (slide 19).
- *Qual o problema da passagem por referência?* Um ponteiro só vale no espaço de endereço do próprio processo (slide 21). A solução é **copiar/restaurar**, o que fica difícil com listas, árvores e grafos. Por isso o `.proto` só tem valores.
- *A RPC é totalmente transparente?* Não. Espaços de endereço diferentes, heterogeneidade de máquinas e falhas independentes (slide 20).

---

## 2. REST: requisição-resposta sobre HTTP

### Definição

- **REST (fora do material):** estilo arquitetural (Fielding, 2000) baseado em **recursos** identificados por URL e manipulados pela **interface uniforme** do HTTP (GET, POST, PUT, DELETE). O servidor **não guarda estado de sessão** do cliente.
- **No material:** o slide 20 diz que "em aplicações Web, RPC perdeu espaço para comunicação REST". Pelos conceitos da aula, REST é:
  - comunicação **transiente** (slide 6) e **síncrona** no modelo **requisição-resposta** (slide 7);
  - **discreta** (slide 11);
  - **confiável**, sobre **TCP orientado a conexão** (slides 10, 26–28).

### Característica principal

**Recursos + interface uniforme + stateless.** Em vez de chamar **procedimentos** definidos numa IDL (RPC), o cliente aplica um conjunto **fixo** de operações (os verbos HTTP) a **recursos**. Cada requisição é **independente**.

### Pontos fortes

- **Interoperabilidade máxima:** qualquer cliente HTTP funciona (Node, curl, navegador), **sem IDL nem stub**. A RPC precisa dos dois (slides 22–23).
- **Stateless:** qualquer réplica atende qualquer requisição, o que facilita escalar.
- **Simplicidade:** JSON é texto, e o código de status já diz o resultado.
- Cache em GET; documentação OpenAPI gerada a partir do código (`/docs`).

### Onde está no código

| Conceito | Onde | Fonte |
|---|---|---|
| **Recursos identificados por URL** | `rest/server/server.py:33,40,47,57,65` | (fora do material) |
| **Interface uniforme (verbos)** | mesmas linhas: `@app.get` / `post` / `put` / `delete` | (fora do material) |
| **Stateless** | `rest/server/server.py:1-4` (comentário); nenhuma rota lê sessão | (fora do material) |
| Estado **do recurso** (não da sessão) | `rest/server/server.py:17` | — |
| **Códigos de status** | 404 em `server.py:43`; 201 em `:47` + `Location` em `:52`; 204 em `:65`; 422 via `:21` | — |
| **Servidor socket TCP** (`bind`/`listen`/`accept`) e **concorrente** | `rest/server/server.py:74` (`uvicorn.run`) | slides 27–31 |
| **Requisição-resposta síncrona**: o cliente espera a resposta | `rest/client/client.js:7-8` (`await fetch`) | slide 7 |
| Sequência da demo | `rest/client/client.js:24-32` | — |

### Roteiro do vídeo (≈ 4 min)

| Tempo | Ação | O que falar/apontar |
|---|---|---|
| 0:00 | Abertura | "O slide 20 diz que, na Web, a RPC perdeu espaço para o REST. Pelos conceitos da aula, REST é **transiente, síncrono, requisição-resposta, discreto e confiável** sobre TCP." |
| 0:40 | `server.py:33-68` | Recurso + verbo em cada rota; status 201/204/404; stateless. |
| 1:20 | `client.js:7-8` | "`await fetch`: o cliente **bloqueia esperando a resposta**, como no slide 7." |
| 1:40 | T1: `docker compose up --build server` · T2: `docker compose run --rm client` | 201 + Location, 200, 204, 404, 422; log `[Server]`. |
| 2:40 | `curl -i` (GET e POST) | **Interoperabilidade** sem IDL nem stub. Headers HTTP. |
| 3:15 | Navegador em `localhost:8000/docs` | OpenAPI automático; "Try it out". |
| 3:40 | Fechamento | REST × RPC: os dois são transientes e síncronos. A RPC usa IDL, stubs e procedimentos; o REST usa verbos padronizados sobre recursos, sem stub. |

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

- *REST é RPC?* Os dois são transientes, síncronos e de requisição-resposta. A diferença é a abstração: a RPC chama **procedimentos** definidos numa **IDL** com stubs; o REST aplica **verbos padronizados** a **recursos**, sem stub.
- *PUT × POST?* POST cria (o servidor escolhe o id) e não é idempotente. PUT substitui um recurso identificado e é **idempotente** (p. 193).
- *Onde está o stateless se há um dicionário em memória?* Ele é o **estado do recurso** (seria um banco). Stateless significa não guardar **sessão do cliente**.
- *Por que 422 e não 400?* 422 indica uma requisição bem formada que falhou na validação (Pydantic, `server.py:21`).

---

## 3. RabbitMQ: Middleware Orientado a Mensagens (MOM) e AMQP

### Definição

- **MOM / sistema de enfileiramento de mensagens:**
  - oferece comunicação **assíncrona persistente**;
  - armazena as mensagens a **médio prazo**, sem exigir que remetente ou receptor estejam ativos;
  - tolera que envio e recepção levem **minutos**;
  - as aplicações se comunicam **inserindo mensagens em filas específicas** (slides 53–54 · p. 206).
- **AMQP:** protocolo aberto criado em 2006 porque cada sistema de filas era **proprietário** e não interoperava (slide 67 · p. 218). É ao mesmo tempo **serviço, protocolo e interface** de mensagens (slide 68).
- **RabbitMQ:** "uma das implementações mais populares do AMQP" (slide 79). É baseado no AMQP 0.9 e acrescenta as **exchanges**.

### Característica principal

**Comunicação fracamente acoplada no tempo** (slides 54–57 · Fig. 4.26):
- a mensagem fica na fila até ser removida, esteja o remetente ou o receptor rodando ou não;
- o remetente só tem garantia de que a mensagem **será inserida na fila**;
- **não há garantia de QUANDO ou SE** ela será lida (slide 54).

### Pontos fortes

- Remetente e receptor **independentes no tempo**: as 4 combinações (a)–(d) do slide 57.
- **Message broker:** intermediário que cuida de **roteamento, armazenamento temporário e entrega**, além de converter formatos (slide 65).
- **Interoperabilidade** via AMQP (slide 67).
- **Confiabilidade ponta a ponta**: o receptor avisa quando terminou (slide 74).
- Os sistemas de filas de uso geral oferecem **entrega garantida, prioridades, balanceamento de carga e tolerância a falhas** (Nota 4.12, p. 212). É a lista do enunciado.

### Onde está no código: arquitetura geral e AMQP

| Conceito | Onde | Fonte |
|---|---|---|
| **Gerenciador de filas / broker** como processo separado | `rabbitmq/docker-compose.yml:3` | slides 60–62, 65–66 |
| **Conexão** AMQP sobre **TCP** (contêiner de canais) | `rabbitmq/1_roteamento/producer.py:38` | slide 69 |
| **Canal** | `rabbitmq/1_roteamento/producer.py:39` | slide 69 |
| **`put`**: anexa a mensagem à fila | `basic_publish`, em `rabbitmq/1_roteamento/producer.py:43` | slide 58 |
| **`notify`**: callback chamado quando chega mensagem | `basic_consume(... on_message_callback=...)`, em `rabbitmq/1_roteamento/consumer.py:34` | slide 58 |
| **Endereçamento** pelo nome exclusivo da fila | `routing_key="tarefas"`, em `rabbitmq/2_balanceamento/producer.py:15` | slide 58 |
| **Controle de fluxo por créditos** (o receptor diz quantas mensagens aceita) | `basic_qos(prefetch_count=1)`, em `rabbitmq/3_persistencia/consumer.py:15` | slide 71 |
| **Nós**: produtor, consumidor e fila | `producer.py` / `consumer.py` / `queue_declare` | slide 76 |

### 3.1 Roteamento: tipos de exchange

- **Definição (slide 79):** o produtor não manipula filas diretamente. Ele fala com uma **exchange**, que coloca a mensagem em uma ou mais filas. **A exchange nunca armazena mensagens**: só garante que cada uma vá para a fila certa.
- **Característica:** o roteamento é feito por **regras do broker** (*bindings*), o "repositório de regras" do message broker (slides 65–66).
- **Ponto forte:** o produtor não conhece os consumidores. É o *publish-subscribe* do broker.
- **Detalhe que mostra domínio:** o AMQP **não oferece primitivas de publish-subscribe** e espera que isso venha de gerenciadores especializados (slide 77 · p. 221). As exchanges do RabbitMQ preenchem essa lacuna.

| Tipo (slide 80) | Regra | Onde |
|---|---|---|
| **direct** | chave **exata**. Se várias filas usam a mesma chave, **funciona como fanout** | `rabbitmq/1_roteamento/consumer.py:21` |
| **topic** | **padrões** `*` (1 palavra) e `#` (0 ou mais) | `rabbitmq/1_roteamento/consumer.py:21` |
| **fanout** | **todas** as filas ligadas; ignora a chave | `rabbitmq/1_roteamento/consumer.py:23` |
| **headers** (além do slide) | pelos cabeçalhos da mensagem; `x-match` all/any | `rabbitmq/1_roteamento/consumer.py:27` |
| default exchange | direto para a fila com o nome da chave | `rabbitmq/2_balanceamento/producer.py:15` |
| declaração / mensagens de exemplo | — | `rabbitmq/1_roteamento/producer.py:40` / `:11-34` |

> **Publish-subscribe (slide 39):** se ninguém se inscreveu, **a mensagem se perde**. Dá para mostrar publicando no fanout sem consumidor ligado.

### 3.2 Balanceamento de carga: round-robin e ponderado

- **Definição:** é o padrão **pipeline** do ZeroMQ. O socket *Push* distribui as mensagens para os *Pull* de forma equilibrada, em **round-robin** (slide 41). No MOM, várias aplicações podem **compartilhar uma fila** (p. 206).
- **Característica:** o RabbitMQ entrega em **round-robin por consumidor**. O **peso** é implementado registrando N consumidores no mesmo worker.
- **Ponto forte:** escala horizontalmente. Basta subir mais workers, sem mudar o produtor.

| Conceito | Onde |
|---|---|
| Fila compartilhada | `rabbitmq/2_balanceamento/producer.py:11` e `rabbitmq/2_balanceamento/worker.py:15` |
| **Peso = nº de consumidores** | `rabbitmq/2_balanceamento/worker.py:26-27` |
| Ack ao terminar | `rabbitmq/2_balanceamento/worker.py:23` |

### 3.3 Persistente × transiente

- **Definição:** persistente = o middleware guarda até entregar. Transiente = descarta se não puder entregar (slides 5–6). No AMQP, a mensagem é marcada como **durável**, e um nó intermediário que não garante durabilidade **rejeita** a mensagem (slide 77).
- **Característica:** não basta a **fila** ser persistente; a **mensagem** também precisa ser marcada como persistente. Uma fila pode conter os dois tipos (p. 217).
- **Ponto forte:** a mensagem sobrevive à queda do broker (tolerância a falhas).

| Conceito | Onde |
|---|---|
| Fila durável × transiente | `rabbitmq/3_persistencia/producer.py:11-12` |
| Mensagem Persistent × Transient | `rabbitmq/3_persistencia/producer.py:17-20` |
| Nome de host fixo (os dados sobrevivem ao restart) | `rabbitmq/docker-compose.yml:4` |

### 3.4 Com e sem confirmação de recebimento

- **Definição: os 3 passos da transferência AMQP** (slides 72–74):
  1. o stub do remetente marca a mensagem como **não resolvida** e a envia; o stub do receptor também a registra como não resolvida;
  2. o receptor processa e avisa que **concluiu**; a mensagem passa a **resolvida** no remetente;
  3. o remetente avisa o receptor, e os dois **esquecem** a mensagem.

  Isso dá **confiabilidade real ponta a ponta**. O receptor também pode indicar se a mensagem foi **aceita** ou **rejeitada** (slide 77).
- **Característica:** os dois lados podem confirmar.
  - **Consumidor → broker (ack):** sem ack, a mensagem continua "não resolvida" e **volta para a fila** se o consumidor cair.
  - **Broker → produtor (publisher confirms):** o produtor espera o broker aceitar a mensagem, que é o **ponto de sincronização (1)** (p. 173). É a "RPC síncrona para o gerenciador de filas" do slide 79. Sem confirms, o envio é assíncrono.
- **Ponto forte:** nenhuma mensagem se perde se um consumidor falhar no meio do processamento.

| Conceito | Onde |
|---|---|
| **Ack manual** (passo 2: "concluí") | `rabbitmq/3_persistencia/consumer.py:21-22` |
| **Auto-ack** (resolvida já na entrega) | `rabbitmq/3_persistencia/consumer.py:10,26` |
| Créditos: uma mensagem por vez | `rabbitmq/3_persistencia/consumer.py:15` |
| **Publisher confirms** (síncrono na submissão) | `rabbitmq/3_persistencia/producer.py:14` |

### 3.5 Prioridade

- **Definição:** variações do `get` podem buscar a mensagem por **prioridade** (p. 207). No IBM MQ, as mensagens saem por prioridade e, entre as de mesma prioridade, em **FIFO** (p. 217).
- **Característica:** a fila declara a prioridade máxima, e cada mensagem traz a sua.
- **Ponto forte:** o urgente passa na frente sem precisar de outra fila.

| Conceito | Onde |
|---|---|
| Fila com prioridade | `rabbitmq/4_prioridade/producer.py:9` |
| Prioridade da mensagem | `rabbitmq/4_prioridade/producer.py:15` |
| Uma por vez, e o broker escolhe a de maior prioridade a cada ack | `rabbitmq/4_prioridade/consumer.py:11,16` |

### 3.6 Interoperabilidade

- **Definição:** o AMQP foi criado justamente porque as soluções de fila eram proprietárias e quem escolhia o fabricante X ficava preso a X (slide 67).
- **Onde:** `rabbitmq/5_interoperabilidade/consumer.js:10-20`. É um consumidor **Node** com o mesmo AMQP (conexão `:10`, canal `:11`, bind `:16`) recebendo o que o **Python** publicou.

### Preparação

```bash
cd ~/dev/sandbox/TCC00362/rabbitmq && docker compose up -d
```

```bash
cd ~/dev/sandbox/TCC00362/rabbitmq && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && (cd 5_interoperabilidade && npm install)
```

Em cada terminal novo, dentro de `rabbitmq/` (o `export` esconde um aviso do pika):

```bash
source .venv/bin/activate && export PYTHONWARNINGS=ignore::DeprecationWarning
```

Conferir as filas:

```bash
docker compose exec rabbitmq rabbitmqctl list_queues name durable messages
```

Deixe o painel aberto em http://localhost:15672 (guest/guest). Depois do `docker compose restart rabbitmq`, espere ~5 s.

### Roteiro do vídeo (≈ 5 min, o mais denso: ensaie)

| Tempo | Demo | Comandos e o que falar |
|---|---|---|
| 0:00 | Abertura | "MOM: comunicação **assíncrona persistente**, **fracamente acoplada no tempo** (slides 53–54). RabbitMQ implementa **AMQP**, que nasceu para dar interoperabilidade (slide 67). A diferença do RabbitMQ são as **exchanges** (slide 79)." |
| 0:30 | **direct** | T1: `python 1_roteamento/consumer.py direct error` · T2: `python 1_roteamento/consumer.py direct info warning` · T3: `python 1_roteamento/producer.py direct`. "A exchange só roteia, **nunca armazena** (slide 79)." |
| 1:00 | **topic** | `consumer.py topic "pedido.*.criado"` e `"pedido.br.#"` + `producer.py topic`. `*` = 1 palavra, `#` = 0 ou mais (slide 80). |
| 1:25 | **fanout** e **headers** | Dois `consumer.py fanout` → ambos recebem (slide 80). `headers ...` (all: 1 msg) × `--any` (3 msgs). |
| 1:50 | **Interoperabilidade** | `node 5_interoperabilidade/consumer.js error warning` + `python 1_roteamento/producer.py direct`. |
| 2:10 | **Round-robin** | `worker.py A` · `worker.py B` · `producer.py 12` → 6/6. "É o **pipeline** do slide 41." |
| 2:35 | **Ponderado** | `worker.py A 1` · `worker.py B 3` · `producer.py 12` → 3/9. Mostrar `worker.py:26-27`. |
| 3:00 | **Persistente × transiente** | `python 3_persistencia/producer.py --confirm` → `list_queues` (5 e 5) → `docker compose restart rabbitmq` → só `fila_duravel` sobra. "A **mensagem** tem que ser durável, e não só a fila (slide 77 · p. 217)." |
| 3:40 | **Ack manual × auto-ack** | `python 3_persistencia/consumer.py fila_duravel` → Ctrl+C na 2ª → `list_queues`: 4 (a não resolvida voltou). `... --auto-ack` → Ctrl+C → 0. "Os **3 passos do AMQP** (slides 72–74)." |
| 4:20 | **Prioridade** | `python 4_prioridade/producer.py` (3, 9, 1, 7...) → **depois** `python 4_prioridade/consumer.py` → 10, 9, 8... |
| 4:45 | Fechamento | Acoplamento fraco no tempo, broker com roteamento e armazenamento, confiabilidade ponta a ponta. |

> Os comandos e a saída esperada também estão em `rabbitmq/README.md`. Se o tempo apertar, mostre fanout/headers rápido e use o tempo em balanceamento, persistência, ack e prioridade, que o enunciado pede.

### Perguntas prováveis

- *ZeroMQ e RabbitMQ oferecem tipos equivalentes?* (lista, Q12) Em parte. *Pub-sub* ≈ exchange **fanout/topic**; *pipeline* (push/pull round-robin) ≈ **fila compartilhada com workers**; *requisição-resposta* ≈ RPC sobre filas. Diferença: o ZeroMQ é **sem broker e transiente** (sockets); o RabbitMQ tem **broker** e pode ser **persistente**.
- *Por que o consumidor da prioridade sobe depois?* A prioridade só reordena o que está **esperando na fila**.
- *Round-robin ponderado é nativo?* Não. O round-robin é por **consumidor**, então peso = nº de consumidores.
- *Fila durável basta?* Não. Fila durável **e** mensagem persistente (p. 217).

---

## 4. Apache Kafka: log distribuído de eventos (fora do material)

### Definição

- **Kafka (fora do material):** plataforma de *streaming* de eventos baseada num **log distribuído, particionado e replicado**. Produtores **anexam** eventos a um **tópico**, dividido em **partições** (logs *append-only*, em que cada mensagem tem um **offset**). Consumidores **leem** o log **sem apagá-lo**.
- **Classificação com os conceitos da aula:**
  - comunicação **persistente e assíncrona** (slides 5, 8), como a MOM (slide 53);
  - **publish-subscribe por tópico via broker** (slide 65 · p. 211);
  - comunicação em **fluxo**: eventos relacionados pela **ordem** dentro da partição (slide 11);
  - os *consumer groups* se comportam como o **pipeline**: cada mensagem vai para um membro do grupo (slide 41).

### Característica principal

**Ler não remove a mensagem.**
- Na MOM da aula, `get` e `poll` **retiram** a primeira mensagem da fila (slide 58).
- No Kafka, o consumidor faz `poll`, mas a mensagem **continua no log**; o que avança é o **offset** do grupo.

Daí vem o **replay**.

### Pontos fortes

- **Replay / retenção:** um grupo novo relê tudo. A mensagem só é apagada pela retenção, nunca pelo consumo.
- **Ordem por chave:** mesma chave → mesma partição → ordem garantida (fluxo).
- **Escala horizontal:** partições distribuídas entre os consumidores do grupo e entre brokers.
- **Vários grupos independentes** leem o mesmo fluxo, cada um no seu ritmo.
- Alto volume, integração entre sistemas, *event sourcing*.

### Onde está no código

| Conceito | Onde | Ligação com o material |
|---|---|---|
| Broker em modo KRaft (sem ZooKeeper) | `kafka/docker-compose.yml:4,9` | broker (slide 65) |
| **Tópico particionado** | `kafka/criar_topico.py:9` | tópico do pub/sub (slide 65 · p. 211) |
| **Publicação assíncrona** (`put`) | `kafka/producer.py:22` | `put` (slide 58) / envio não bloqueante (slide 8) |
| **Confirmação do broker** via callback | `kafka/producer.py:10-16`; `:24` (`flush` espera as confirmações) | sincronização no ponto (1) (p. 173) |
| **Chave → partição** (ordem por chave) | `kafka/producer.py:18,22` | fluxo (slide 11) |
| **Consumer group** | `kafka/consumer.py:10`; partições atribuídas em `:14-17` | pipeline (slide 41) |
| **`poll` que não remove** | `kafka/consumer.py:21` | contraste com `poll` que retira (slide 58) |
| **Offset** | início em `kafka/consumer.py:11`; exibido em `:27`; confirmado ao sair em `:31` | — |
| **Interoperabilidade** (consumidor Node) | `kafka/node-consumer/consumer.js:10,19,22` | — |

### Kafka × RabbitMQ (o enunciado pede explicitamente)

| | RabbitMQ (MOM / AMQP, material) | Kafka (fora do material) |
|---|---|---|
| Modelo | **Fila**: o broker roteia e entrega | **Log**: o consumidor controla a posição (offset) |
| Depois de consumir | **Removida** após o ack (`get`/`poll` retiram, slide 58) | **Fica no log**; pode ser relida (replay) |
| Entrega | Broker **empurra** (`notify`/callback, slide 58) | Consumidor **puxa** (`poll`) |
| Roteamento | Exchanges: direct, topic, fanout, headers (slide 80) | Tópico + partição por chave |
| Ordem | Por fila | Por partição (fluxo por chave) |
| Balanceamento | Round-robin entre consumidores da fila | Partições divididas entre os membros do grupo |
| Prioridade | Sim | Não |
| Persistência | Por fila **e** por mensagem (slide 77) | Sempre: tudo vai para o log, com retenção |
| Ponto forte | Tarefas, roteamento rico, garantias por mensagem | Volume, replay, vários consumidores independentes, histórico |

Frase de efeito: **"No RabbitMQ a mensagem é uma tarefa a ser feita; no Kafka é um fato que aconteceu e fica registrado."**

### Preparação

```bash
cd ~/dev/sandbox/TCC00362/kafka && docker compose up -d
```

```bash
cd ~/dev/sandbox/TCC00362/kafka && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && (cd node-consumer && npm install)
```

Em cada terminal: `source .venv/bin/activate`. UI em http://localhost:8080.

- Rode um consumidor uma vez antes de gravar: o primeiro join de grupo após subir o broker demora alguns segundos.
- Para recomeçar do zero: `docker compose down -v && docker compose up -d`.

### Roteiro do vídeo (≈ 5 min)

| Tempo | Demo | Comandos e o que falar |
|---|---|---|
| 0:00 | Abertura | "Kafka não está na aula. Pelos conceitos dela, é **persistente, assíncrono, publish-subscribe por tópico e em fluxo**. A diferença para a fila da aula: **ler não retira a mensagem**." |
| 0:40 | Criar e produzir | `python criar_topico.py` · `python producer.py` → `ana`→0, `carla`→1, `eva`→2. Ordem só **dentro da partição**. Callback `producer.py:10-16`: confirmação do broker. |
| 1:30 | Offset por grupo | `python consumer.py grupo-a` lê 9 → Ctrl+C → de novo: **0** → `producer.py 3` → lê só as novas. |
| 2:20 | **Replay** | `python consumer.py grupo-b` → lê **tudo**. "No slide 58, `get` **retira** a mensagem. Aqui ela continua no log." |
| 2:50 | Grupo dividindo partições | Dois `consumer.py grupo-c` → partições diferentes → `producer.py 6` → mensagens divididas (**pipeline**, slide 41). Ctrl+C em um → rebalanceamento. |
| 3:50 | Interoperabilidade | `cd node-consumer && node --no-warnings consumer.js grupo-node` |
| 4:10 | UI | Grupos, offsets e lag. |
| 4:30 | Fechamento | Tabela Kafka × RabbitMQ. |

### Perguntas prováveis

- *4 consumidores num grupo com 3 partições?* Um fica ocioso. O paralelismo máximo é o nº de partições.
- *Kafka garante ordem?* Só dentro da partição, por isso usamos chave.
- *Quando a mensagem é apagada?* Pela retenção (tempo/tamanho), nunca pelo consumo.
- *Kafka é MOM?* Pelos critérios da aula, sim: persistente, assíncrono, desacoplado no tempo. Mas o modelo é de **log**, não de **fila**.

---

## Conclusão (se falar dos quatro juntos)

| | gRPC | REST | RabbitMQ | Kafka |
|---|---|---|---|---|
| Modelo da aula | RPC | requisição-resposta | MOM / AMQP | MOM pub-sub (fora do material) |
| Persistente? | não | não | sim (configurável) | sim (log) |
| Síncrono? | sim (cliente com callback) | sim | não (ou ponto 1 com confirms) | não (ou ponto 1 com callback) |
| Discreta / fluxo | as duas | discreta | discreta | fluxo |
| Lados ativos ao mesmo tempo? | **sim** | **sim** | não | não |
| Abstração | procedimento | recurso | fila / exchange | tópico / partição / offset |
| Contrato | IDL (`.proto`) | verbos HTTP + JSON | AMQP + nomes de exchange/fila | tópico + formato da mensagem |

O resumo do livro (p. 234–235) diz que a RPC é síncrona e que a MOM oferece comunicação persistente e assíncrona, usada onde a RPC não é apropriada.

---

## Apêndice — Lista de exercícios (respostas curtas ligadas ao trabalho)

1. **Por que cada camada tem seu próprio cabeçalho?** Cada camada é independente e só lê o cabeçalho da sua camada no outro lado (p. 166–167). Um cabeçalho único acoplaria todas as camadas, e trocar o protocolo de uma exigiria mudar todas. *No trabalho:* AMQP e HTTP/2 rodam sobre TCP sem saber dos detalhes dele.
2. **Por que serviços de transporte costumam ser inadequados para aplicações distribuídas?** Só oferecem `send`/`receive` de baixo nível, sem **transparência de distribuição** (p. 163–164). Os sockets são frágeis e só suportam TCP/UDP: qualquer recurso extra fica por conta do programador (p. 198–199, slide 43). Daí a necessidade de **middleware**: RPC, MOM.
3. **Faz sentido implementar comunicação persistente assíncrona com RPC?** Sim, se a RPC for usada só para **entregar a mensagem a um gerenciador de filas**, que é quem garante a persistência. O IBM MQ faz isso com aplicações remotas (p. 213–214), e no RabbitMQ a exchange permite ao produtor uma "RPC síncrona ou assíncrona para o gerenciador de filas" (slide 79). *No trabalho:* `basic_publish` com `confirm_delivery` (`rabbitmq/3_persistencia/producer.py:14`).
4. **Por que a comunicação transiente síncrona tem problemas de escalabilidade?** O remetente fica **bloqueado** esperando, e os dois lados precisam estar **ativos ao mesmo tempo** (slide 7). Com muitos clientes ou alta latência (rede de longa distância), recursos ficam presos esperando, e qualquer falha do receptor derruba a operação. *No trabalho:* derrubar o servidor gRPC gera `UNAVAILABLE`.
5. **Persistente × transiente:** ver seção 0 (slides 5–6).
6. **Síncrona × assíncrona em requisição-resposta:** na síncrona, o cliente bloqueia no envio **e** no recebimento da resposta (slide 7). Na assíncrona, o envio pode ser bloqueante ou não, mas o **recebimento da resposta é não bloqueante**, o que oculta a latência (slide 9). *No trabalho:* `await fetch` (REST) × callback do gRPC (`client.js:84-89`).
7. **Discreta × fluxo:** discreta = cada mensagem é uma unidade completa. Fluxo = mensagens relacionadas por ordem ou tempo (slide 11). *No trabalho:* `add` (discreta) × `fibonacci` / `sum` / `runningaverage` (fluxo) no gRPC; Kafka (fluxo ordenado por partição).
8. **Etapas da RPC e onde síncrona e assíncrona diferem:** as 10 etapas do slide 16. Na síncrona, o cliente só volta na etapa 10 (slide 17). Na assíncrona, o servidor **confirma o recebimento logo após receber a requisição** (antes de executar), o cliente segue, e o resultado chega depois por **callback** (slides 18–19). Na RPC de uma via, nem a confirmação é esperada.
9. **Problema da passagem por referência:** um ponteiro só faz sentido no espaço de endereço do processo (slide 21). Solução: **copiar/restaurar**, o que é difícil para estruturas complexas (listas, árvores, grafos) e tem custo de desempenho.
10. **O que é a IDL?** Linguagem para definir a interface chamada pelo cliente e implementada pelo servidor. É **compilada** para gerar os stubs de cliente e servidor, em **várias linguagens** (slide 23). *No trabalho:* `grpc/calculator.proto`.
11. **Padrões do ZeroMQ:**
    - **par:** bidirecional, um único par conectado (slide 36);
    - **requisição-resposta:** REQ/REP; o REQ bloqueia até receber resposta (slide 37);
    - **publica-subscreve:** PUB/SUB; sem assinante, a mensagem se perde (slide 39);
    - **pipeline:** PUSH/PULL com distribuição em **round-robin** (slide 41).
12. **ZeroMQ e RabbitMQ são equivalentes?** Ver a primeira pergunta da seção 3. Os padrões têm correspondência, mas o ZeroMQ é sem broker e transiente; o RabbitMQ tem broker, armazena, pode ser persistente e confirma ponta a ponta.
13. **Arquitetura geral de um sistema de filas** (slides 59–64):
    - **fila de fonte:** local ao remetente;
    - **fila de destino:** especificada na mensagem;
    - **gerenciadores de fila:** processo separado ou biblioteca;
    - **repassadores:** roteadores entre gerenciadores; ajudam a escalar e fazem multicast.

    *No trabalho:* o container RabbitMQ é o gerenciador de filas como processo separado.
14. **O que é o AMQP?** Protocolo aberto de filas de mensagens (2006), criado para acabar com a dependência de soluções proprietárias. É **serviço, protocolo e interface** de mensagens (slides 67–68).
15. **Arquitetura de comunicação do AMQP** (slides 69–71):
    - **conexão:** TCP, estável, contêiner de vários **canais** unidirecionais;
    - **sessão:** dois canais, para comunicação bidirecional;
    - **link:** acompanha o status das mensagens, com **controle de fluxo por créditos**.

    *No trabalho:* `BlockingConnection` (`producer.py:38`), `channel()` (`:39`), `basic_qos` (`3_persistencia/consumer.py:15`).
16. **Passo a passo da transferência no AMQP:** os 3 passos (não resolvida → concluída → resolvida e esquecida) da seção 3.4 (slides 72–74). *No trabalho:* `basic_ack` em `3_persistencia/consumer.py:22`.
17. **Função do broker:** intermediário entre produtores e consumidores. Faz **roteamento, armazenamento temporário e entrega**, e **converte formatos** com um repositório de regras e plugins (slides 65–66). *No trabalho:* o RabbitMQ (exchanges e filas) e o broker do Kafka.
