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

    def Table(self, request, context):
        logger.info(f"[Server] - Recebendo solicitação de tabuada do {request.a}")
        for i in range(1, 11):
            time.sleep(0.5)
            yield calculator_pb2.MathResponse(result=request.a * i)

server = grpc.server(futures.ThreadPoolExecutor(max_workers=4))
calculator_pb2_grpc.add_CalculatorServicer_to_server(Calculator(), server)
server.add_insecure_port('[::]:50051')
logger.info("Iniciando servidor gRPC na porta 50051...")
server.start()
logger.info("Servidor gRPC iniciado. Aguardando conexões...")
server.wait_for_termination()
