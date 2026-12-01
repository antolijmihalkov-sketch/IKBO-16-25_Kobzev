# Test the result in both operand orders.
acc = 191
mem[100] = acc
acc = 250
acc = min(acc, mem[100])
mem[200] = acc
acc = 100
acc = min(acc, mem[100])
mem[201] = acc
