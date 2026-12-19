import ast

text = open("order.txt").read()
order = ast.literal_eval(text)
print("paid:", order["paid"])
