import logging
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(threadName)s] %(message)s")

app = FastAPI(title="API de Tarefas")

# dicionário em memória faz papel de banco
tarefas = {}
proximo_id = 1


class TarefaEntrada(BaseModel):
    titulo: str
    concluida: bool = False


@app.middleware("http")
async def log_requisicao(request: Request, call_next):
    response = await call_next(request)
    logger.info(f"[Server] - {request.method} {request.url.path} -> {response.status_code}")
    return response


@app.get("/", include_in_schema=False)
def pagina():
    return FileResponse(Path(__file__).parent / "index.html")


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
    response.headers["Location"] = f"/tarefas/{proximo_id}"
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
    uvicorn.run(app, host="0.0.0.0", port=8000, access_log=False)
