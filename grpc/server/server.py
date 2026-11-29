from concurrent import futures
import grpc 
import calculator_pb2, calculator_pb2_grpc

import logging
import time

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(threadName)s] %(message)s")

class Calculator(calculator_pb2_grpc.CalculatorServicer):
    def Add(self, request, context):
        logger.info(f"[Server] - Recebendo solicitação de adição: {request.a} + {request.b}")
        result = request.a + request.b
        return calculator_pb2.MathResponse(result=result)

    def Subtract(self, request, context):
        logger.info(f"[Server] - Recebendo solicitação de subtração: {request.a} - {request.b}")
        time.sleep(5)  # simula uma operação lenta, para mostrar a assincronicidade
        result = request.a - request.b
        logger.info(f"[Server] - Resultado da subtração: {result}")
        return calculator_pb2.MathResponse(result=result)

    # Server streaming: recebe n e envia os n primeiros termos, um a um
    def Fibonacci(self, request, context):
        logger.info(f"[Server] - Recebendo solicitação de Fibonacci com n = {request.n}")
        a, b = 0, 1
        for _ in range(request.n):
            logger.info(f"[Server] - Enviando termo: {a}")
            yield calculator_pb2.Number(value=a)
            a, b = b, a + b
            time.sleep(0.5)  # simula demora, para ver os termos chegando aos poucos

    # Client streaming: recebe vários números e responde uma única vez com a soma
    def Sum(self, request_iterator, context):
        total = 0
        for number in request_iterator:
            logger.info(f"[Server] - Número recebido: {number.value}")
            total += number.value
        logger.info(f"[Server] - Stream encerrado. Soma total: {total}")
        return calculator_pb2.MathResponse(result=total)

    # Bidirecional: a cada número recebido, devolve a média acumulada até ali
    def RunningAverage(self, request_iterator, context):
        total, count = 0, 0
        for number in request_iterator:
            total += number.value
            count += 1
            logger.info(f"[Server] - Número recebido: {number.value}")
            logger.info(f"[Server] - Enviando média parcial: {total / count}")
            yield calculator_pb2.MathResponse(result=total / count)

server = grpc.server(futures.ThreadPoolExecutor(max_workers=4))
calculator_pb2_grpc.add_CalculatorServicer_to_server(Calculator(), server)
server.add_insecure_port('[::]:50051')
logger.info("Iniciando servidor gRPC na porta 50051...")
server.start()
logger.info("Servidor gRPC iniciado. Aguardando conexões...")
server.wait_for_termination()
