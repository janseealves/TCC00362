// Cliente REST em Node puro (fetch nativo, sem dependências)
const BASE = process.env.REST_SERVER || "http://localhost:8000";

const pausa = () => new Promise((r) => setTimeout(r, 1000)); // facilita a gravação do vídeo

// Envia a requisição e imprime método, caminho, status e corpo JSON
async function req(method, path, body) {
  const res = await fetch(BASE + path, {
    method,
    headers: body ? { "Content-Type": "application/json" } : {},
    body: body ? JSON.stringify(body) : undefined,
  });
  const texto = await res.text(); // 204 vem sem corpo
  const json = texto ? JSON.parse(texto) : null;
  console.log(`[Client] - ${method} ${path} -> ${res.status} ${texto}`);
  const location = res.headers.get("location");
  if (location) console.log(`[Client] -   Location: ${location}`);
  await pausa();
  return json;
}

async function main() {
  console.log(`[Client] - Servidor: ${BASE}\n`);
  await req("POST", "/tarefas", { titulo: "Estudar REST" });
  await req("POST", "/tarefas", { titulo: "Gravar o vídeo" });
  await req("GET", "/tarefas");
  await req("GET", "/tarefas/1");
  await req("PUT", "/tarefas/1", { titulo: "Estudar REST", concluida: true });
  await req("GET", "/tarefas?concluida=true");
  await req("DELETE", "/tarefas/2");
  await req("GET", "/tarefas/2"); // já foi removida -> 404
  await req("POST", "/tarefas", { concluida: true }); // sem titulo -> 422
}

main().catch((err) => console.log(`[Client] - Erro: ${err.message}`));
