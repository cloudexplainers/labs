import json, kitchen_pb2 as pb
from google.protobuf.json_format import MessageToDict

order = pb.Order(id=41, pizza="Pepperoni", quantity=1, extra_cheese=True)
as_json = json.dumps(MessageToDict(order, preserving_proto_field_name=True), separators=(",", ":")).encode()
print("JSON:", len(as_json), "bytes ", as_json.decode())
print("gRPC:", len(order.SerializeToString()), "bytes ", order.SerializeToString().hex(" "))
