"""The kitchen: another of the shop's own servers. It speaks gRPC on port 50051."""
from concurrent import futures
import grpc, kitchen_pb2 as pb, kitchen_pb2_grpc as rpc


class Kitchen(rpc.KitchenServicer):
    def Cook(self, order, ctx):
        return pb.Ticket(oven=2, minutes=9)


s = grpc.server(futures.ThreadPoolExecutor(4))
rpc.add_KitchenServicer_to_server(Kitchen(), s)
s.add_insecure_port("127.0.0.1:50051")
s.start()
s.wait_for_termination()
