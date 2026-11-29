// Consumidor Node lendo o que o producer Python gravou (interoperabilidade via Kafka).
// Rodar: npm install && node consumer.js GRUPO   (Ctrl+C para sair)
const { Kafka, logLevel } = require("kafkajs");

const grupo = process.argv[2];
const kafka = new Kafka({
  brokers: [process.env.KAFKA_BROKER || "localhost:9092"],
  logLevel: logLevel.NOTHING,
});
const consumer = kafka.consumer({ groupId: grupo });

async function main() {
  await consumer.connect();
  consumer.on(consumer.events.GROUP_JOIN, (e) => {
    const parts = e.payload.memberAssignment.pedidos || [];
    console.log(`[Consumer Node ${grupo}] - partições atribuídas: [${parts.sort()}]`);
  });
  // fromBeginning: grupo novo começa do início do log
  await consumer.subscribe({ topic: "pedidos", fromBeginning: true });
  console.log(`[Consumer Node ${grupo}] - aguardando mensagens...`);
  await consumer.run({
    eachMessage: async ({ partition, message }) => {
      console.log(`[Consumer Node ${grupo}] - partição ${partition} | offset ${message.offset} | chave ${message.key} | valor ${message.value}`);
    },
  });
}

process.on("SIGINT", async () => {
  await consumer.disconnect(); // sai do grupo limpo
  console.log(`[Consumer Node ${grupo}] - encerrado`);
  process.exit(0);
});

main();
