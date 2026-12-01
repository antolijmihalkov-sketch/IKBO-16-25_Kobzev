# Copy three words from addresses 100..102 to 200..202.
acc = 7
mem[100] = acc
acc = 11
mem[101] = acc
acc = 19
mem[102] = acc

acc = 100
acc = mem[acc + 0]
mem[200] = acc
acc = 100
acc = mem[acc + 1]
mem[201] = acc
acc = 100
acc = mem[acc + 2]
mem[202] = acc
