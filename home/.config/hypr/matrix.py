import random, time

W, H = 64, 36
icons = [0xf303, 0xf17c, 0xe702, 0xe73c, 0xf489, 0xf186, 0xf005, 0xf219, 0xf023]
chars = "0123456789" + "".join(map(chr, icons))
gap = "\u00a0"
t = time.time()

cols = []
for x in range(W):
    r = random.Random(x)
    speed, length = r.uniform(11, 22), r.randint(14, 26)
    cycle = H + length + r.randint(8, 30)
    cols.append((int(t * speed + r.randrange(cycle)) % cycle, length))

for y in range(H):
    line = []
    for x, (head, length) in enumerate(cols):
        d = head - y
        if 0 <= d < length and d % 2 != 0:
            c = random.Random(x * 100 + d).choice(chars)
            color = "#ffffff" if d == 0 else "#a0a0a0"
            line.append(f'<span foreground="{color}">{c}</span>')
        else:
            line.append(gap)
    print(gap.join(line))
