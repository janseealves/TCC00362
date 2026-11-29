// Interoperabilidade: consumidor em Node (amqplib) recebendo de um produtor Python.
// Usa a exchange direct "logs_direct" do exemplo de roteamento, via protocolo AMQP.
// Rodar: node consumer.js error   (e em outro terminal: python ../1_roteamento/producer.py direct)
const amqp = require("amqplib");

const chaves = process.argv.slice(2);
const host = process.env.RABBIT_HOST || "localhost";

async function main() {
  const conexao = await amqp.connect(`amqp://${host}`);
  const canal = await conexao.createChannel();

  await canal.assertExchange("logs_direct", "direct", { durable: false }); // mesmo valor do Python
  const { queue } = await canal.assertQueue("", { exclusive: true }); // fila exclusiva, nome automático
  for (const chave of chaves) {
    await canal.bindQueue(queue, "logs_direct", chave);
  }

  console.log(`[Consumer Node] - aguardando chaves [${chaves}]. Ctrl+C para sair`);
  canal.consume(queue, (msg) => {
    console.log(`[Consumer Node] - chave=${msg.fields.routingKey} corpo=${msg.content.toString()}`);
  }, { noAck: true });

  process.on("SIGINT", async () => {
    console.log("\n[Consumer Node] - encerrado");
    await conexao.close();
    process.exit(0);
  });
}

main().catch((erro) => console.error("[Consumer Node] - erro:", erro.message));
