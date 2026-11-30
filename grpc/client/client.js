const path = require("path");
const readline = require("readline");
const grpc = require("@grpc/grpc-js");
const protoLoader = require("@grpc/proto-loader");

// Carrega o contrato em tempo de execução (no Node não é preciso gerar código)
// defaults: true -> campos com valor padrão (ex.: result = 0) viram 0 em vez de undefined
const def = protoLoader.loadSync(path.join(__dirname, "..", "calculator.proto"), { defaults: true });
const { calculator } = grpc.loadPackageDefinition(def);

const address = process.env.GRPC_SERVER || "localhost:50051";
const client = new calculator.Calculator(address, grpc.credentials.createInsecure());

// Métodos definidos no .proto (Add, Subtract, ...)
const methods = Object.keys(calculator.Calculator.service);

console.log(`Conectado a ${address}. Métodos: ${methods.join(", ")}`);
console.log("Uso: <método> <a> <b>   ex.: add 8 3 | table 7   (Ctrl+D para sair)");

const rl = readline.createInterface({ input: process.stdin, output: process.stdout, prompt: "calc> " });
rl.prompt();

rl.on("line", (line) => {
  const [name, a, b] = line.trim().split(/\s+/);
  const method = methods.find((m) => m.toLowerCase() === name.toLowerCase());

  if (name.toLowerCase() === "table" && !isNaN(a)) {
    const call = client.Table({ a: Number(a) });
    call.on("data", (res) => console.log(`[Client] - Recebido: ${res.result}`));
    call.on("end", () => {
      console.log(`[Client] - Tabuada de ${a} finalizada`);
      if (!rl.closed) rl.prompt();
    });
    call.on("error", (err) => {
      console.log(`[Client] - Erro: ${err.details}`);
      if (!rl.closed) rl.prompt();
    });
    return rl.prompt();
  }

  if (!method || isNaN(a) || isNaN(b)) {
    if (name) console.log("Uso: <método> <a> <b>   ex.: add 8 3 | table 7");
    return rl.prompt();
  }

  console.log(`[Client] - Enviando ${method}(${a}, ${b})`);
  client[method]({ a: Number(a), b: Number(b) }, (err, res) => {
    if (err) console.log(`[Client] - Erro: ${err.details}`);
    else console.log(`\n[Client] - Resultado de ${method}(${a}, ${b}): ${res.result}`);
    if (!rl.closed) rl.prompt(); // a resposta pode chegar depois do Ctrl+D
  });
  rl.prompt(); // não espera a resposta: o client fica livre para a próxima operação
});
