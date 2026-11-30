# TCC00362 — Protocolos de comunicação distribuída

Cada pasta é independente, com seu próprio README e docker-compose. Os exemplos combinam Python com Node.js ou com o navegador, para demonstrar interoperabilidade.

| Pasta | Protocolo | O que demonstra |
|---|---|---|
| [grpc/](grpc/) | gRPC | Contrato `.proto`, servidor Python, cliente Node, chamadas unárias (Add, Subtract) e server streaming (tabuada) |
| [rest/](rest/README.md) | REST | CRUD de `/tarefas` numa página web, verbos e status HTTP, curl, Swagger em `/docs` |
| [rabbitmq/](rabbitmq/README.md) | RabbitMQ | Exchanges direct/fanout/topic/headers, round-robin (simples e ponderado), persistência, ack, prioridade |
| [kafka/](kafka/README.md) | Apache Kafka | Partições e chaves, consumer groups, offsets, replay, diferença para o RabbitMQ |
