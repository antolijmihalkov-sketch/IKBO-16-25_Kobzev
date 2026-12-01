# Source vector at 100..107; scalar at 50; result at 200..207.
acc = 191
mem[50] = acc

acc = 192
mem[100] = acc
acc = 193
mem[101] = acc
acc = 200
mem[102] = acc
acc = 255
mem[103] = acc
acc = 256
mem[104] = acc
acc = 1000
mem[105] = acc
acc = 65535
mem[106] = acc
acc = 16777215
mem[107] = acc

acc = 100
acc = mem[acc + 0]
acc = min(acc, mem[50])
mem[200] = acc

acc = 100
acc = mem[acc + 1]
acc = min(acc, mem[50])
mem[201] = acc

acc = 100
acc = mem[acc + 2]
acc = min(acc, mem[50])
mem[202] = acc

acc = 100
acc = mem[acc + 3]
acc = min(acc, mem[50])
mem[203] = acc

acc = 100
acc = mem[acc + 4]
acc = min(acc, mem[50])
mem[204] = acc

acc = 100
acc = mem[acc + 5]
acc = min(acc, mem[50])
mem[205] = acc

acc = 100
acc = mem[acc + 6]
acc = min(acc, mem[50])
mem[206] = acc

acc = 100
acc = mem[acc + 7]
acc = min(acc, mem[50])
mem[207] = acc
