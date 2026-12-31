import socket

print("Building your report...")
db = socket.create_connection(("10.0.0.9", 5432))
print("Done.")
