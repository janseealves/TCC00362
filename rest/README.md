# REST - API de tarefas

Servidor Python (FastAPI) que também serve uma página web simples para usar a API. Recurso: `/tarefas`, guardado em memória.

## Como rodar

```bash
docker compose up --build     # sobe o servidor em http://localhost:8000
docker compose logs server    # log de cada requisição
docker compose down
```

- Página: http://localhost:8000 (o painel "Requisições" mostra cada chamada HTTP feita pela página)
- Documentação OpenAPI/Swagger: http://localhost:8000/docs

## Exemplos com curl

```bash
# Criar (201 + header Location)
curl -i -X POST localhost:8000/tarefas -H 'Content-Type: application/json' -d '{"titulo":"Estudar REST"}'

# Listar (e filtrar)
curl -i localhost:8000/tarefas
curl -i 'localhost:8000/tarefas?concluida=true'

# Buscar uma (200) ou inexistente (404)
curl -i localhost:8000/tarefas/1
curl -i localhost:8000/tarefas/99

# Atualizar (substitui titulo e concluida)
curl -i -X PUT localhost:8000/tarefas/1 -H 'Content-Type: application/json' -d '{"titulo":"Estudar REST","concluida":true}'

# Remover (204, sem corpo)
curl -i -X DELETE localhost:8000/tarefas/1

# Corpo inválido (422)
curl -i -X POST localhost:8000/tarefas -H 'Content-Type: application/json' -d '{}'
```

Também funciona no navegador: abra http://localhost:8000/tarefas (GET).
