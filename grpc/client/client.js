const path = require("path");
const grpc = require("@grpc/grpc-js");
const protoLoader = require("@grpc/proto-loader");

const def = protoLoader.loadSync(path.join(__dirname, "..", "calculator.proto"));
const { calculator } = grpc.loadPackageDefinition(def);

const client = new calculator.Calculator("localhost:50051", grpc.credentials.createInsecure());

client.Add({ a: 2, b: 3 }, (err, res) => {
  if (err) return console.error(err);
  console.log("2 + 3 =", res.result);
});

client.Subtract({ a: 10, b: 4 }, (err, res) => {
  if (err) return console.error(err);
  console.log("10 - 4 =", res.result);
});
