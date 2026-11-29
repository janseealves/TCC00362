# Build context: pasta grpc/ (precisa enxergar o calculator.proto)
FROM node:24-slim

WORKDIR /app/client

COPY client/package.json client/package-lock.json ./
RUN npm ci --omit=dev

# O client.js lê ../calculator.proto em tempo de execução
COPY calculator.proto /app/
COPY client/client.js .

CMD ["node", "client.js"]
