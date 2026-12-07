import re, sys
asm = open('../work/assets.s').read()
bad = []
for name, body in re.findall(r'^_pal_(\w+):\n  \.byte ([^\n]+)', asm, re.M):
    vals = [int(v.strip()[1:], 16) for v in body.split(',')]
    used = sorted(set(vals))
    for v in vals:
        if v > 0x3F or (v & 0x0F) in (0x0D, 0x0E, 0x0F) and v != 0x0F or v in (0x2D, 0x3D):
            bad.append((name, hex(v)))
    print(name, ' '.join('%02X' % v for v in used))
src = open('../src/main.c').read()
for v in re.findall(r'pal_buf\[\d+\]\s*=\s*([^;]+);', src):
    for h in re.findall(r'0x([0-9A-Fa-f]{2})', v):
        x = int(h, 16)
        if (x & 0x0F) in (0x0D, 0x0E, 0x0F) and x != 0x0F or x in (0x2D, 0x3D) or x > 0x3F: bad.append(('main.c', h))
print('kit colours', re.search(r'kitcol\[2\] = \{([^}]+)\}', src).group(1))
print('BAD:', bad if bad else 'none')
