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

// Métodos definidos no .proto (Add, Subtract, Fibonacci, Sum, RunningAverage)
const methods = Object.keys(calculator.Calculator.service);

console.log(`Conectado a ${address}. Métodos: ${methods.join(", ")}`);
console.log("Uso (Ctrl+D para sair):");
console.log("  add 8 3                  unária");
console.log("  fibonacci 6              server streaming");
console.log("  sum 1 2 3 4              client streaming");
console.log("  runningaverage 10 20 30  bidirecional");

// Envia os números um a um, com 0,5s entre eles, e encerra o envio (usado por sum e runningaverage)
async function enviarAosPoucos(call, numeros) {
  for (const n of numeros) {
    console.log(`[Client] - Enviando número: ${n}`);
    call.write({ value: n });
    await new Promise((resolve) => setTimeout(resolve, 500));
  }
  call.end();
}

// Cada chamada de stream recebe os argumentos do comando e um "terminou" para reexibir o prompt
const streams = {
  // Server streaming: 1 requisição, vários dados chegando do servidor
  fibonacci: (args, terminou) => {
    const call = client.Fibonacci({ n: args[0] });
    call.on("data", (num) => console.log(`[Client] - Termo recebido: ${num.value}`));
    call.on("end", () => { console.log("[Client] - Fibonacci finalizado"); terminou(); });
    call.on("error", (err) => { console.log(`[Client] - Erro: ${err.details}`); terminou(); });
  },

  // Client streaming: vários números enviados, uma única resposta no final
  sum: (args, terminou) => {
    const call = client.Sum((err, res) => {
      if (err) console.log(`[Client] - Erro: ${err.details}`);
      else console.log(`[Client] - Soma: ${res.result}`);
      terminou();
    });
    enviarAosPoucos(call, args);
  },

  // Bidirecional: envia números e recebe as médias parciais ao mesmo tempo
  runningaverage: (args, terminou) => {
    const call = client.RunningAverage();
    call.on("data", (res) => console.log(`[Client] - Média parcial: ${res.result}`));
    call.on("end", () => { console.log("[Client] - RunningAverage finalizado"); terminou(); });
    call.on("error", (err) => { console.log(`[Client] - Erro: ${err.details}`); terminou(); });
    enviarAosPoucos(call, args);
  },
};

const rl = readline.createInterface({ input: process.stdin, output: process.stdout, prompt: "calc> " });
rl.prompt();

rl.on("line", (line) => {
  const [name = "", ...rest] = line.trim().split(/\s+/);
  const args = rest.map(Number);
  const comando = name.toLowerCase();
  const argsValidos = args.length > 0 && args.every((x) => !isNaN(x));
  const terminou = () => { if (!rl.closed) rl.prompt(); }; // a resposta pode chegar depois do Ctrl+D

  if (streams[comando] && argsValidos) {
    streams[comando](args, terminou);
    return; // o prompt volta quando o stream terminar
  }

  // Unária: 1 requisição, 1 resposta
  const method = methods.find((m) => m.toLowerCase() === comando);
  if (method && !streams[comando] && args.length === 2 && argsValidos) {
    const [a, b] = args;
    console.log(`[Client] - Enviando ${method}(${a}, ${b})`);
    client[method]({ a, b }, (err, res) => {
      if (err) console.log(`[Client] - Erro: ${err.details}`);
      else console.log(`\n[Client] - Resultado de ${method}(${a}, ${b}): ${res.result}`);
      terminou();
    });
    return rl.prompt(); // não espera a resposta: o client fica livre para a próxima operação
  }

  if (name) console.log("Uso: add 8 3 | fibonacci 6 | sum 1 2 3 4 | runningaverage 10 20 30");
  rl.prompt();
});
