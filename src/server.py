import grpc
from concurrent import futures
from generated.proto import email_service_pb2_grpc
from .service import EmailService
from .database import init_db
import os
from dotenv import load_dotenv
load_dotenv()



def serve():
    init_db()

    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    email_service_pb2_grpc.add_EmailServiceServicer_to_server(
        EmailService(), server
    )

    port = os.getenv('PORT', '50051')
    server.add_insecure_port(f'[::]:{port}')
    server.start()
    print(f"Server started on port {port}")
    server.wait_for_termination()


if __name__ == '__main__':
    serve()