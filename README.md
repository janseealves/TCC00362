# TCC00362 — Protocolos de comunicação distribuída

Cada pasta é independente, com seu próprio README e docker-compose. Todas usam **Python e Node.js** se comunicando, para demonstrar interoperabilidade.

| Pasta | Protocolo | O que demonstra |
|---|---|---|
| [grpc/](grpc/) | gRPC | Contrato `.proto`, servidor Python, cliente Node, os 4 tipos de chamada (unária, server/client streaming, bidirecional) |
| [rest/](rest/) | REST | CRUD de `/tarefas`, verbos e status HTTP, curl, Swagger em `/docs` |
| [rabbitmq/](rabbitmq/README.md) | RabbitMQ | Exchanges direct/fanout/topic/headers, round-robin (simples e ponderado), persistência, ack, prioridade |
| [kafka/](kafka/README.md) | Apache Kafka | Partições e chaves, consumer groups, offsets, replay, diferença para o RabbitMQ |

Roteiro dos vídeos e da teoria: [ROTEIRO.md](ROTEIRO.md).
