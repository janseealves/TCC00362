# Build context: pasta grpc/ (precisa enxergar o calculator.proto)
FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /app/server

COPY server/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Gera o código Python a partir do contrato durante o build
COPY calculator.proto /app/
RUN python -m grpc_tools.protoc -I/app \
      --python_out=. --grpc_python_out=. \
      /app/calculator.proto

COPY server/server.py .

EXPOSE 50051
CMD ["python", "server.py"]
