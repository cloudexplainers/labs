import grpc, kitchen_pb2 as pb, kitchen_pb2_grpc as rpc

kitchen = rpc.KitchenStub(grpc.insecure_channel("localhost:50051"))

order = pb.Order(id=41, pizza="Pepperoni", quantity=1)
ticket = kitchen.Cook(order)

print("oven", ticket.oven, "-", ticket.minutes, "minutes")
