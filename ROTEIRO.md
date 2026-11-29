# Roteiro de gravação — TCC00362

Quatro vídeos, um por protocolo, **até 5 minutos cada**.

**Como ler cada bloco**
- **⏱** é o intervalo de tempo do vídeo.
- **TELA** é o que deve estar aparecendo.
- **FAÇA** é o comando ou a ação.
- A **caixa amarela** é a fala, pronta para ler.

**Antes de gravar qualquer vídeo**
- Feche notificações e aumente a fonte do terminal.
- Deixe os terminais abertos, lado a lado, já na pasta certa.
- Rode cada demo uma vez antes, para baixar imagens e aquecer.
- Abra no editor os arquivos que vai mostrar, já na linha certa.
- Leia a fala em voz alta uma vez cronometrando.

---

## Vídeo 1 — gRPC

### Em poucas palavras

- **O que é:** um jeito de um programa chamar uma função que está em **outro programa**, em outra máquina, como se ela estivesse no próprio código. É o que se chama de **RPC**, chamada de procedimento remoto.
- **Ideia principal:** o **stub**.
  - No cliente, o stub pega a chamada da função, transforma numa mensagem e manda pela rede.
  - No servidor, outro stub abre a mensagem e chama a função de verdade.
  - Quem programa não vê a rede.
- **Por que é bom:**
  - **Contrato único** (o arquivo `.proto`), que gera código para várias linguagens.
  - Mensagens **binárias**, pequenas e rápidas.
  - Várias chamadas na **mesma conexão**.
  - Permite **fluxo**: várias mensagens seguidas numa mesma chamada.
- **Tipo de comunicação:**
  - **Transiente:** se o servidor cair, a mensagem não fica guardada em lugar nenhum.
  - **Síncrona:** pergunta e espera a resposta. No nosso cliente, a espera é por callback, então o terminal não trava.

### Onde está no código

| O quê | Onde |
|---|---|
| Contrato (funções e mensagens) | `grpc/calculator.proto` |
| Geração automática do código | `grpc/server/Dockerfile:12` |
| Stub do cliente / do servidor (gerados) | `grpc/server/calculator_pb2_grpc.py:28` / `:64` |
| Cliente Node lendo o mesmo contrato | `grpc/client/client.js:8-12` |
| Funções do servidor | `grpc/server/server.py:12` (Add) até `:48` |
| Servidor com 4 threads | `grpc/server/server.py:50` |
| Chamada com callback (não trava) | `grpc/client/client.js:78-83` |
| Streams no cliente | `grpc/client/client.js:27-52` |

### Preparação

Terminal 1:

```bash
cd ~/dev/sandbox/TCC00362/grpc && docker compose up --build server
```

Terminal 2:

```bash
cd ~/dev/sandbox/TCC00362/grpc && docker compose run --build --rm client
```

Para desligar tudo no final:

```bash
cd ~/dev/sandbox/TCC00362/grpc && docker compose --profile cli down --remove-orphans
```

### Roteiro (4:45)

#### ⏱ 0:00 – 0:25 · Abertura
**TELA:** editor com `calculator.proto`

> Neste vídeo eu vou mostrar o gRPC. O gRPC é uma forma de RPC, chamada de procedimento remoto: o cliente chama uma função como se ela estivesse no próprio programa, mas quem executa é outro processo, que pode estar em outra máquina. Aqui o servidor é em Python e o cliente é em Node, e os dois conversam sem problema.

#### ⏱ 0:25 – 1:05 · O contrato
**TELA:** `calculator.proto`, passando pelas linhas

> Tudo começa por este arquivo, o contrato. Ele é escrito numa linguagem neutra, que não é Python nem JavaScript, e descreve quais funções existem e que dados cada uma recebe e devolve. Temos Add e Subtract, que são chamadas simples: uma pergunta, uma resposta. E temos três funções com a palavra *stream*, que trabalham com fluxo de mensagens: no Fibonacci o servidor manda várias respostas; no Sum o cliente manda vários números; e no RunningAverage os dois lados mandam ao mesmo tempo.

#### ⏱ 1:05 – 1:40 · Os stubs
**TELA:** `server/Dockerfile` linha 12 → `calculator_pb2_grpc.py` linhas 28 e 64

> A partir do contrato, uma ferramenta gera código automaticamente: é esta linha aqui no Dockerfile. Ela cria duas peças: o stub do cliente, aqui, e o stub do servidor, aqui. O stub é o intermediário. No cliente, ele transforma a chamada da função numa mensagem binária e manda pela rede. No servidor, ele faz o caminho inverso: abre a mensagem e chama a função de verdade. É isso que esconde a rede de quem programa.

#### ⏱ 1:40 – 1:55 · Duas linguagens
**TELA:** `client/client.js` linhas 8 a 12

> No cliente em Node eu nem preciso gerar código antes: ele lê o mesmo arquivo `.proto` quando o programa começa e monta o stub sozinho. Mesmo contrato, duas linguagens diferentes conversando. Isso é interoperabilidade.

#### ⏱ 1:55 – 2:10 · Subindo
**FAÇA:** subir o servidor no terminal 1 e o cliente no terminal 2

> Vou subir o servidor neste terminal e o cliente neste outro. Repare que o cliente já mostra a lista de métodos que ele leu do contrato.

#### ⏱ 2:10 – 2:30 · Chamada simples
**FAÇA:** `add 8 3`

> Chamando *add 8 3*. O cliente empacotou os dois números e mandou; o servidor recebeu, olha o log dele aqui, calculou e devolveu 11. Para quem programou o cliente, foi só uma chamada de função.

#### ⏱ 2:30 – 3:00 · Não trava
**FAÇA:** `subtract 10 4` e, logo em seguida, `add 1 1`

> Agora um detalhe importante. O subtract demora cinco segundos, de propósito. Vou chamar o subtract e, logo em seguida, o add. Olha: o add respondeu primeiro. O cliente não ficou travado esperando; a resposta chega depois, por callback. E o servidor atendeu as duas chamadas ao mesmo tempo, cada uma numa thread: dá para ver os nomes diferentes no log.

#### ⏱ 3:00 – 3:20 · Fluxo do servidor
**FAÇA:** `fibonacci 8`

> Agora o fluxo. No *fibonacci 8* eu faço uma pergunta só, e o servidor vai mandando os termos um por um, conforme calcula. Ele não espera terminar tudo para responder.

#### ⏱ 3:20 – 3:35 · Fluxo do cliente
**FAÇA:** `sum 1 2 3 4`

> O contrário: no *sum* o cliente manda os números um a um, o servidor vai recebendo, e só no final devolve uma resposta: a soma, 10.

#### ⏱ 3:35 – 3:55 · Fluxo nos dois sentidos
**FAÇA:** `runningaverage 10 20 30`

> E o bidirecional: a cada número que eu envio, o servidor já devolve a média parcial. Os dois lados falando ao mesmo tempo, na mesma conexão.

#### ⏱ 3:55 – 4:10 · Servidor fora do ar
**FAÇA:** Ctrl+C no terminal 1, depois `add 1 2` no terminal 2

> Por último, vou derrubar o servidor e chamar de novo. Erro: indisponível. Isso mostra que o gRPC é comunicação transiente: se o outro lado não está no ar, a mensagem não fica guardada em lugar nenhum.

#### ⏱ 4:10 – 4:45 · Fechamento

> Resumindo: o gRPC dá transparência, porque a chamada remota parece local; tem um contrato forte, que gera código para várias linguagens; e é eficiente, com mensagens binárias e várias chamadas na mesma conexão. O ponto fraco é que cliente e servidor precisam estar ligados ao mesmo tempo. É aí que entram as filas de mensagens, que eu mostro nos outros vídeos.

> **Dica:** rode um comando de stream por vez. Se disparar vários seguidos, as linhas se misturam na tela.

---

## Vídeo 2 — REST

### Em poucas palavras

- **O que é:** um jeito de organizar uma API em torno de **coisas** (recursos), cada uma com um **endereço** (URL). Para mexer nelas, usam-se as ações padrão do HTTP:
  - **GET** para ler;
  - **POST** para criar;
  - **PUT** para substituir;
  - **DELETE** para apagar.
- **Ideia principal:**
  - **Interface uniforme:** sempre os mesmos verbos, para qualquer recurso.
  - **Sem estado:** o servidor não lembra do cliente entre uma requisição e outra; cada requisição traz tudo de que precisa.
- **Por que é bom:**
  - **Qualquer cliente HTTP funciona** (navegador, curl, qualquer linguagem) sem gerar código.
  - Fácil de ler (JSON).
  - Fácil de escalar: qualquer cópia do servidor atende qualquer requisição.
- **Tipo de comunicação:** **transiente** e **síncrona**, no formato pergunta e resposta.

### Onde está no código

| O quê | Onde |
|---|---|
| Rotas (recurso + verbo) | `rest/server/server.py:29-64` |
| Sem estado (só o recurso fica guardado) | `rest/server/server.py:12-13` |
| "Banco" das tarefas | `rest/server/server.py:13` |
| Status 201 + endereço do novo recurso | `rest/server/server.py:43-48` |
| Status 404 / 204 | `rest/server/server.py:39` / `:61` |
| Validação dos dados (422) | `rest/server/server.py:17` |
| Cliente esperando a resposta | `rest/client/client.js:5-6` |

### Preparação

Terminal 1:

```bash
cd ~/dev/sandbox/TCC00362/rest && docker compose up --build server
```

Terminal 2:

```bash
cd ~/dev/sandbox/TCC00362/rest && docker compose run --rm client
```

Comandos curl:

```bash
curl -i localhost:8000/tarefas
```

```bash
curl -i -X POST localhost:8000/tarefas -H 'Content-Type: application/json' -d '{"titulo":"gravar video"}'
```

Navegador: `http://localhost:8000/docs`

> Suba o servidor **limpo** antes de gravar (Ctrl+C e subir de novo): os ids das tarefas começam do 1.

### Roteiro (4:05)

#### ⏱ 0:00 – 0:25 · Abertura
**TELA:** editor com `server.py`

> Neste vídeo eu mostro o REST. No gRPC a gente chamava funções. No REST a gente trabalha com recursos: cada coisa do sistema tem um endereço, uma URL, e a gente usa as ações padrão do HTTP para mexer nela. Meu recurso aqui são tarefas, num servidor em Python, e o cliente é em Node.

#### ⏱ 0:25 – 1:05 · As rotas
**TELA:** `server.py` linhas 29 a 64

> Olha como o código fica organizado. GET em */tarefas* lista tudo. GET em */tarefas/* com um id busca uma tarefa. POST cria, PUT substitui e DELETE apaga. Sempre os mesmos verbos, para qualquer recurso: isso se chama interface uniforme. E a resposta vem com um código de status que já diz o que aconteceu: 201 é criado, 204 é apagado, 404 é não encontrado.

#### ⏱ 1:05 – 1:25 · Sem estado
**TELA:** `server.py` linhas 12 e 13

> Outro ponto: o servidor não guarda sessão do cliente. Cada requisição chega com tudo de que precisa: o endereço, a ação e os dados. Por isso dá para colocar várias cópias do servidor e qualquer uma atende. Este dicionário aqui é só onde as tarefas ficam guardadas; faria o papel de um banco de dados.

#### ⏱ 1:25 – 1:40 · O cliente
**TELA:** `client.js` linhas 5 e 6

> No cliente, o *await fetch* faz a requisição e espera a resposta. É comunicação síncrona: pergunta e espera.

#### ⏱ 1:40 – 2:45 · Rodando
**FAÇA:** subir o servidor no terminal 1 e rodar o cliente no terminal 2. Vá falando enquanto as linhas aparecem.

> Subindo o servidor e rodando o cliente. Primeiro ele cria duas tarefas: status 201, e o servidor devolve no cabeçalho *Location* o endereço da tarefa nova. Depois lista, busca a tarefa 1, marca como concluída com PUT e filtra só as concluídas. Agora apaga a tarefa 2: 204, sem conteúdo. Se eu buscar a 2 de novo: 404, ela não existe mais. E por último mando uma tarefa sem título: 422, o servidor recusou porque os dados são inválidos. Do outro lado, o servidor registrou cada requisição.

#### ⏱ 2:45 – 3:15 · Qualquer cliente serve
**FAÇA:** os dois comandos `curl -i`

> Agora o que eu acho mais forte no REST. Eu não preciso de nenhum código especial para falar com esse servidor. Com o curl, direto do terminal, eu listo e crio tarefas. O *-i* mostra os cabeçalhos HTTP de verdade: o status, o tipo do conteúdo, o Location.

#### ⏱ 3:15 – 3:40 · Pelo navegador
**FAÇA:** abrir `localhost:8000/docs`, expandir um GET e clicar em *Try it out*

> E até pelo navegador: em */docs* aparece uma documentação gerada automaticamente a partir do código. Dá para testar uma chamada aqui mesmo.

#### ⏱ 3:40 – 4:05 · Fechamento

> Comparando com o gRPC: os dois são pergunta e resposta, e os dois precisam do servidor no ar. Mas o gRPC exige o contrato e o código gerado, enquanto o REST funciona com qualquer cliente HTTP. Por isso o REST domina na web, e o gRPC aparece mais entre serviços internos, onde o desempenho importa mais.

---

## Vídeo 3 — RabbitMQ

### Em poucas palavras

- **O que é:** mensageria. Em vez de falar direto um com o outro, os programas deixam mensagens numa **fila**, dentro de um servidor intermediário (o **broker**). Usa o protocolo **AMQP**, que é um padrão aberto.
- **Ideia principal:** **desacoplamento no tempo**. Quem envia e quem recebe **não precisam estar ligados ao mesmo tempo**: a mensagem espera na fila.
- **As peças:**
  - **exchange:** o "porteiro". Recebe a mensagem e decide para quais filas ela vai. Não guarda nada.
  - **fila:** guarda as mensagens até alguém pegar.
  - **binding:** a regra que liga uma exchange a uma fila.
- **Tipos de exchange:**
  - **direct:** a chave tem que ser exata.
  - **topic:** a chave tem padrões; `*` vale uma palavra e `#` vale qualquer quantidade.
  - **fanout:** manda para todas as filas ligadas, ignora a chave.
  - **headers:** decide pelos cabeçalhos da mensagem.
- **Por que é bom:**
  - Aguenta quedas: a mensagem espera na fila.
  - Distribui a carga entre vários workers.
  - Roteamento flexível.
  - Você escolhe as garantias: persistência, confirmação, prioridade.
  - Linguagens diferentes conversam pelo mesmo protocolo.
- **Tipo de comunicação:** **persistente** (se você quiser) e **assíncrona**: envia e segue a vida.

### Onde está no código

| O quê | Onde |
|---|---|
| Conexão e canal com o broker | `rabbitmq/1_roteamento/producer.py:33-34` |
| Publicar na exchange | `rabbitmq/1_roteamento/producer.py:38` |
| Regras de cada tipo de exchange | `rabbitmq/1_roteamento/consumer.py:18` (direct/topic), `:20` (fanout), `:24` (headers) |
| Receber por callback | `rabbitmq/1_roteamento/consumer.py:31` |
| Peso do worker | `rabbitmq/2_balanceamento/worker.py:22-23` |
| Fila durável × transiente | `rabbitmq/3_persistencia/producer.py:8-9` |
| Mensagem persistente × transiente | `rabbitmq/3_persistencia/producer.py:14-17` |
| Confirmação do broker ao produtor | `rabbitmq/3_persistencia/producer.py:11` |
| Ack manual do consumidor | `rabbitmq/3_persistencia/consumer.py:17-18` |
| Prioridade (fila e mensagem) | `rabbitmq/4_prioridade/producer.py:6` e `:11` |
| Consumidor em Node | `rabbitmq/5_interoperabilidade/consumer.js` |

### Preparação

Subir o RabbitMQ:

```bash
cd ~/dev/sandbox/TCC00362/rabbitmq && docker compose up -d
```

Instalar as dependências (uma vez só):

```bash
cd ~/dev/sandbox/TCC00362/rabbitmq && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && (cd 5_interoperabilidade && npm install)
```

Em **cada** terminal novo, dentro de `rabbitmq/`:

```bash
source .venv/bin/activate && export PYTHONWARNINGS=ignore::DeprecationWarning
```

Ver quantas mensagens há em cada fila:

```bash
docker compose exec rabbitmq rabbitmqctl list_queues name durable messages
```

Painel: `http://localhost:15672` (usuário e senha: guest). Depois de reiniciar o RabbitMQ, espere uns 5 segundos.

### Roteiro (5:00, o mais corrido: ensaie)

#### ⏱ 0:00 – 0:25 · Abertura
**TELA:** painel do RabbitMQ

> Agora o RabbitMQ, que é mensageria. Até aqui, cliente e servidor precisavam estar ligados ao mesmo tempo. Aqui não: quem envia deixa a mensagem numa fila dentro do RabbitMQ, e quem recebe pega quando puder. Ele usa o protocolo AMQP, que é um padrão aberto, então Python e Node conversam pelo mesmo protocolo.

#### ⏱ 0:25 – 0:50 · A exchange
**TELA:** `1_roteamento/producer.py` linhas 33 a 38

> Um detalhe importante: o produtor não coloca a mensagem direto na fila. Ele entrega para uma exchange, que funciona como um porteiro: olha a mensagem, consulta as regras e decide em quais filas ela entra. A exchange não guarda nada; quem guarda é a fila. E existem tipos diferentes de exchange.

#### ⏱ 0:50 – 1:15 · Direct
**FAÇA:**
- T1: `python 1_roteamento/consumer.py direct error`
- T2: `python 1_roteamento/consumer.py direct info warning`
- T3: `python 1_roteamento/producer.py direct`

> Direct: a chave tem que ser exata. Um consumidor pediu só *error*; o outro pediu *info* e *warning*. Publiquei os três tipos de log... e cada um recebeu só o que pediu.

#### ⏱ 1:15 – 1:40 · Topic
**FAÇA:**
- T1: `python 1_roteamento/consumer.py topic "pedido.*.criado"`
- T2: `python 1_roteamento/consumer.py topic "pedido.br.#"`
- T3: `python 1_roteamento/producer.py topic`

> Topic: a chave tem padrões. O asterisco vale uma palavra; a cerquilha vale qualquer quantidade. Um consumidor quer pedido, de qualquer país, criado. O outro quer tudo de pedido do Brasil. O pedido criado no Brasil chegou nos dois; o pagamento não chegou em nenhum.

#### ⏱ 1:40 – 2:00 · Fanout e headers
**FAÇA:**
- dois `consumer.py fanout` + `producer.py fanout`
- `consumer.py headers formato=pdf tipo=relatorio` e depois o mesmo com `--any`, cada um com `producer.py headers`

> O fanout é o broadcast: todo mundo que está ligado recebe tudo, e a chave é ignorada. E o headers decide pelos cabeçalhos da mensagem: com *all* precisa bater tudo, com *any* basta um.

#### ⏱ 2:00 – 2:15 · Outra linguagem
**FAÇA:**
- T1: `node 5_interoperabilidade/consumer.js error warning`
- T2: `python 1_roteamento/producer.py direct`

> E aqui um consumidor em Node recebendo o que o Python publicou. Mesmo protocolo, linguagens diferentes.

#### ⏱ 2:15 – 2:35 · Round-robin
**FAÇA:**
- T1: `python 2_balanceamento/worker.py A`
- T2: `python 2_balanceamento/worker.py B`
- T3: `python 2_balanceamento/producer.py 12`

> Agora balanceamento de carga. Dois workers na mesma fila, e o produtor manda 12 tarefas. O RabbitMQ distribui uma para cada, alternando: 6 para o A, 6 para o B. Isso é round-robin.

#### ⏱ 2:35 – 3:00 · Round-robin ponderado
**FAÇA:** Ctrl+C nos workers, depois:
- T1: `python 2_balanceamento/worker.py A 1`
- T2: `python 2_balanceamento/worker.py B 3`
- T3: `python 2_balanceamento/producer.py 12`

**TELA:** `worker.py` linhas 22 e 23

> Ponderado: agora o worker B tem peso 3. No código, peso 3 significa que ele se registra três vezes na fila; então, a cada rodada, ele recebe três vezes mais. Resultado: 3 para o A e 9 para o B.

#### ⏱ 3:00 – 3:35 · Persistente × transiente
**FAÇA:**
1. `python 3_persistencia/producer.py --confirm`
2. `list_queues` (5 e 5)
3. `docker compose restart rabbitmq`, esperar 5 s
4. `list_queues` de novo

> Persistência. Mando 5 mensagens para uma fila durável, com as mensagens marcadas como persistentes, e 5 para uma fila transiente. As duas têm 5. Agora vou reiniciar o RabbitMQ, como se ele tivesse caído... A fila transiente sumiu. A durável continua com as 5. Detalhe: não basta a fila ser durável; a mensagem também tem que ser marcada como persistente, está aqui no código. E o `--confirm` faz o RabbitMQ confirmar para o produtor que recebeu cada mensagem.

#### ⏱ 3:35 – 4:15 · Com e sem confirmação
**FAÇA:**
1. `python 3_persistencia/consumer.py fila_duravel` → Ctrl+C durante a 2ª mensagem → `list_queues`
2. `python 3_persistencia/consumer.py fila_duravel --auto-ack` → Ctrl+C → `list_queues`

> Agora a confirmação do lado de quem recebe. Com o ack manual, o consumidor só avisa que terminou depois de processar. Vou interromper no meio da segunda mensagem... sobraram 4: a que não foi confirmada voltou para a fila, nada se perdeu. Agora com o auto-ack, em que a mensagem conta como entregue assim que sai da fila. Interrompo de novo... zero. As que não foram processadas se perderam.

#### ⏱ 4:15 – 4:35 · Prioridade
**FAÇA:** `python 4_prioridade/producer.py` e **só depois** `python 4_prioridade/consumer.py`

> Prioridade. Publico mensagens com prioridades embaralhadas, 3, 9, 1, 7... e só depois ligo o consumidor. Ele recebe na ordem: 10, 9, 8, 7. A mais urgente passa na frente.

#### ⏱ 4:35 – 5:00 · Fechamento

> Resumindo: com o RabbitMQ, quem envia e quem recebe não precisam estar no ar ao mesmo tempo, o roteamento é flexível, a carga é distribuída entre os workers, e eu escolho as garantias que quero: persistência, confirmação e prioridade.

---

## Vídeo 4 — Kafka

### Em poucas palavras

- **O que é:** uma plataforma de eventos. Funciona como um **livro de registros** (um *log*): cada evento é anotado no fim, em ordem, e **fica guardado**.
- **Ideia principal:** **ler não apaga**. Cada grupo de leitores só marca **até onde já leu**, a posição chamada **offset**.
- **Peças:**
  - **tópico:** o assunto (aqui, `pedidos`).
  - **partições:** o tópico dividido em partes, que podem ser lidas em paralelo. Mensagens com a **mesma chave** caem sempre na **mesma partição**, e isso garante a ordem delas.
  - **grupo de consumidores:** dentro do mesmo grupo, as partições são divididas entre os membros; grupos diferentes recebem tudo.
- **Por que é bom:**
  - **Reler o histórico** (replay).
  - Vários sistemas lendo o mesmo fluxo, cada um no seu ritmo.
  - Ordem garantida por chave.
  - Aguenta muito volume.
- **Tipo de comunicação:** **persistente** e **assíncrona**, em **fluxo**: uma sequência ordenada de eventos.

### Onde está no código

| O quê | Onde |
|---|---|
| Criar tópico com 3 partições | `kafka/criar_topico.py:6` |
| Chave = nome do cliente | `kafka/producer.py:14-18` |
| Confirmação do broker (partição e offset) | `kafka/producer.py:7-12` |
| Grupo do consumidor | `kafka/consumer.py:7` |
| Grupo novo começa do início | `kafka/consumer.py:8` |
| Partições recebidas pelo consumidor | `kafka/consumer.py:11-14` |
| Ler sem apagar | `kafka/consumer.py:18` |
| Consumidor em Node | `kafka/node-consumer/consumer.js` |

### Preparação

Começar do zero:

```bash
cd ~/dev/sandbox/TCC00362/kafka && docker compose down -v && docker compose up -d
```

Instalar as dependências (uma vez só):

```bash
cd ~/dev/sandbox/TCC00362/kafka && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && (cd node-consumer && npm install)
```

Em cada terminal novo, dentro de `kafka/`:

```bash
source .venv/bin/activate
```

Interface web: `http://localhost:8080`.

> Rode um consumidor qualquer uma vez antes de gravar (o primeiro demora alguns segundos). Depois rode o `down -v` de novo para zerar.

### Roteiro (4:45)

#### ⏱ 0:00 – 0:30 · Abertura
**TELA:** interface do Kafka

> Por último, o Kafka. Ele também é mensageria, mas funciona de um jeito diferente do RabbitMQ. No RabbitMQ a mensagem fica numa fila e, quando alguém consome, ela sai. No Kafka as mensagens são anotadas num registro, um log, em ordem, e continuam lá depois de lidas. Quem lê só marca até onde já leu.

#### ⏱ 0:30 – 1:15 · Tópico, partição e chave
**FAÇA:** `python criar_topico.py` e `python producer.py`
**TELA:** `producer.py` linhas 14 a 18

> Criei o tópico *pedidos* com três partições: é o registro dividido em três partes, que podem ser lidas em paralelo. O produtor manda nove pedidos, e cada um tem uma chave: o nome do cliente. Olha: todo pedido da Ana cai na partição 0, os da Carla na 1, os da Eva na 2. Mesma chave, mesma partição, sempre. Isso garante a ordem dos pedidos de cada cliente. E cada mensagem ganha um número de posição, o offset.

#### ⏱ 1:15 – 2:00 · O offset
**FAÇA:**
1. `python consumer.py grupo-a` → Ctrl+C
2. de novo `python consumer.py grupo-a` → Ctrl+C
3. `python producer.py 3`
4. `python consumer.py grupo-a`

> Agora um consumidor do grupo A. Ele lê os nove. Paro e rodo de novo... não lê nada. Ele lembrou até onde tinha lido: o offset ficou salvo. Mando mais três pedidos... e ele lê só os três novos.

#### ⏱ 2:00 – 2:35 · Reler tudo (a grande diferença)
**FAÇA:** `python consumer.py grupo-b`

> Agora a diferença principal para o RabbitMQ. Um consumidor de um grupo novo, o B. Ele lê tudo, desde o começo, inclusive o que o grupo A já tinha lido. As mensagens não foram apagadas quando foram lidas. Isso é o replay: dá para reprocessar o histórico, por exemplo quando um sistema novo entra.

#### ⏱ 2:35 – 3:25 · Dividindo o trabalho
**FAÇA:**
1. T1 e T2: `python consumer.py grupo-c`
2. T3: `python producer.py 6`
3. Ctrl+C no T1

> E o balanceamento: dois consumidores no mesmo grupo C. O Kafka divide as partições entre eles: este ficou com uma, este com as outras duas. Mando seis pedidos, e cada um recebe só os da sua partição. Se eu derrubo um, o Kafka redistribui e o outro assume todas. Grupos diferentes recebem tudo; dentro do mesmo grupo, o trabalho é dividido.

#### ⏱ 3:25 – 3:45 · Outra linguagem
**FAÇA:** `cd node-consumer && node --no-warnings consumer.js grupo-node`

> Um consumidor em Node lendo tudo o que o Python produziu.

#### ⏱ 3:45 – 4:05 · A interface
**TELA:** `localhost:8080` → Consumers

> Na interface dá para ver os grupos, em que offset cada um está em cada partição e quanto ainda falta ler.

#### ⏱ 4:05 – 4:45 · Fechamento: Kafka × RabbitMQ

> Comparando os dois. O RabbitMQ é ótimo para distribuir tarefas: tem roteamento rico, prioridade e confirmação por mensagem, e depois de processada a mensagem sai da fila. O Kafka é um histórico de eventos: guarda tudo, mantém a ordem por chave, aguenta muito volume e deixa vários sistemas lerem o mesmo fluxo, cada um no seu ritmo. Resumindo numa frase: no RabbitMQ a mensagem é uma tarefa a ser feita; no Kafka, é um fato que aconteceu e fica registrado.

| | RabbitMQ | Kafka |
|---|---|---|
| Depois de ler | a mensagem sai da fila | a mensagem fica |
| Quem controla a entrega | o broker empurra | o consumidor puxa |
| Roteamento | direct, topic, fanout, headers | tópico + partição |
| Ordem | por fila | por partição (por chave) |
| Dividir carga | consumidores na mesma fila | partições divididas no grupo |
| Prioridade | sim | não |
| Melhor para | tarefas | histórico de eventos, volume |

---

## Se o professor perguntar

- **Persistente × transiente?**
  - Persistente: o sistema **guarda** a mensagem até conseguir entregar; quem envia e quem recebe não precisam estar ligados. *(RabbitMQ com fila durável, Kafka.)*
  - Transiente: se não der para entregar na hora, **a mensagem se perde**. *(gRPC, REST.)*
- **Síncrona × assíncrona?**
  - Síncrona: quem envia **fica esperando** a resposta, e os dois lados precisam estar ativos. *(REST com `await`.)*
  - Assíncrona: quem envia **segue a vida** e trata a resposta quando ela chegar. *(Callback do gRPC, publicar no RabbitMQ.)*
- **Discreta × fluxo?**
  - Discreta: cada mensagem é completa sozinha. *(add, REST.)*
  - Fluxo: várias mensagens relacionadas, em que a ordem importa. *(fibonacci/sum/runningaverage no gRPC, Kafka.)*
- **Confiável × não confiável?**
  - Confiável: há garantia de que chega e chega inteiro.
  - Não confiável: sem garantia.
  - Todos aqui rodam sobre TCP, que é confiável. O ack do RabbitMQ garante ainda que a mensagem foi **processada**.
- **Como funciona uma chamada RPC, passo a passo?**
  1. O cliente chama o stub.
  2. O stub empacota os parâmetros numa mensagem.
  3. A mensagem vai pela rede.
  4. O stub do servidor desempacota.
  5. A função roda.
  6. O resultado faz o caminho de volta, empacotado do mesmo jeito.
  7. O stub do cliente entrega o resultado.

  Na **síncrona**, o cliente fica parado até o fim. Na **assíncrona**, ele só espera o servidor dizer "recebi" e segue; o resultado chega depois por callback.
- **Por que não dá para passar ponteiro numa RPC?** O ponteiro é um endereço da memória de **um** programa; na outra máquina ele não aponta para nada. Por isso o contrato só tem valores (números, textos), que são copiados.
- **O que é a IDL?** É a linguagem do contrato (aqui, o `.proto`). Descreve as funções e os dados de forma neutra e serve para **gerar** o código do cliente e do servidor em qualquer linguagem.
- **Por que não usar socket direto?** Socket só sabe enviar e receber bytes. Tudo o mais fica por conta do programador: formato, erros, quem está ouvindo, guardar mensagem. gRPC, REST e as filas resolvem isso.
- **Por que a comunicação síncrona transiente escala mal?** Cada cliente fica **parado esperando**, e o servidor precisa estar no ar **naquele momento**. Com muitos clientes ou rede lenta, muitos ficam presos esperando, e uma queda derruba tudo.
- **O que é o broker?** O intermediário entre quem envia e quem recebe. Recebe, **roteia**, **guarda** e **entrega** as mensagens.
- **O que é o AMQP?** Um protocolo **aberto** para filas de mensagens. Existe para que sistemas diferentes, de fabricantes e linguagens diferentes, consigam conversar.
- **Como o AMQP organiza a conexão?** Uma **conexão** TCP com o broker leva vários **canais** dentro dela. O receptor diz quantas mensagens aguenta por vez (no código, o `prefetch`).
- **Como funciona a confirmação no AMQP?**
  1. A mensagem é enviada e fica marcada como "pendente".
  2. Quem recebe processa e avisa que terminou (o **ack**).
  3. Aí os dois lados esquecem a mensagem.

  Se quem recebe cair antes do ack, a mensagem **volta para a fila**.
- **Como é a arquitetura de um sistema de filas?**
  - Cada aplicação coloca mensagens numa fila de saída.
  - Um **gerenciador de filas** cuida delas e as transfere até a fila de destino.
  - Em redes grandes, **repassadores** encaminham entre gerenciadores.
  - Aqui, o RabbitMQ é o gerenciador.
- **ZeroMQ e RabbitMQ fazem a mesma coisa?** Os padrões se parecem:
  - publica-assina ≈ **fanout/topic**;
  - pipeline (distribui em round-robin) ≈ **vários workers na mesma fila**;
  - pergunta-resposta ≈ RPC.

  A diferença: o ZeroMQ não tem servidor no meio e não guarda nada. O RabbitMQ tem o broker e pode guardar.
- **Kafka é fila?** Não. É um **log**: ler não apaga, e cada grupo controla a própria posição.
- **Por que a prioridade só funciona com o consumidor ligando depois?** Só dá para reordenar o que está **esperando** na fila. Se o consumidor já está pronto, cada mensagem é entregue assim que chega.
- **Peso no round-robin é recurso do RabbitMQ?** Não diretamente. O RabbitMQ reveza entre **consumidores**; o worker com peso 3 abre 3 consumidores e, por isso, recebe 3 vezes mais.

---

## Como gerar os .zip para entregar

```bash
cd ~/dev/sandbox/TCC00362 && for p in grpc rest rabbitmq kafka; do git archive --format=zip -o "$p.zip" HEAD "$p"; done
```

> Só entra no .zip o que estiver commitado.
