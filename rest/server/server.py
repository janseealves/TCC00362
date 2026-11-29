# API REST de tarefas. Cada recurso tem uma URL (/tarefas/1) e os verbos HTTP
# dizem a ação (GET, POST, PUT, DELETE).
# Stateless: o servidor não guarda sessão do cliente; cada requisição é
# independente e traz tudo o que precisa (URL, verbo, corpo JSON).
import logging

import uvicorn
from fastapi import FastAPI, HTTPException, Request, Response
from pydantic import BaseModel

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(threadName)s] %(message)s")

app = FastAPI(title="API de Tarefas")

# "Banco de dados" em memória: id -> tarefa
tarefas = {}
proximo_id = 1


class TarefaEntrada(BaseModel):  # o Pydantic valida o corpo; se for inválido, responde 422
    titulo: str
    concluida: bool = False


@app.middleware("http")
async def log_requisicao(request: Request, call_next):
    response = await call_next(request)
    logger.info(f"[Server] - {request.method} {request.url.path} -> {response.status_code}")
    return response


@app.get("/tarefas")
def listar(concluida: bool | None = None):
    if concluida is None:
        return list(tarefas.values())
    return [t for t in tarefas.values() if t["concluida"] == concluida]


@app.get("/tarefas/{id}")
def buscar(id: int):
    if id not in tarefas:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    return tarefas[id]


@app.post("/tarefas", status_code=201)
def criar(entrada: TarefaEntrada, response: Response):
    global proximo_id
    tarefa = {"id": proximo_id, **entrada.model_dump()}
    tarefas[proximo_id] = tarefa
    response.headers["Location"] = f"/tarefas/{proximo_id}"  # onde o novo recurso vive
    proximo_id += 1
    return tarefa


@app.put("/tarefas/{id}")
def atualizar(id: int, entrada: TarefaEntrada):
    if id not in tarefas:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    tarefas[id] = {"id": id, **entrada.model_dump()}
    return tarefas[id]


@app.delete("/tarefas/{id}", status_code=204)
def remover(id: int):
    if id not in tarefas:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    del tarefas[id]


if __name__ == "__main__":
    logger.info("[Server] - Iniciando servidor REST na porta 8000...")
    uvicorn.run(app, host="0.0.0.0", port=8000, access_log=False)  # o log vem do middleware
