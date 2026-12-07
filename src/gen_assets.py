#!/usr/bin/env python3
"""Limpie Foot asset generator: CHR banks, nametables (RLE), palettes,
metasprites, music, sfx and DPCM voice samples.  Outputs work/assets.s,
work/assets.h and work/chr.bin."""
import math, os, random, subprocess, sys, wave, struct
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, 'work')
os.makedirs(WORK, exist_ok=True)
random.seed(1234)

# ---------------------------------------------------------------- font
FONT = {
'A':["01110","10001","10001","11111","10001","10001","10001"],
'B':["11110","10001","10001","11110","10001","10001","11110"],
'C':["01110","10001","10000","10000","10000","10001","01110"],
'D':["11110","10001","10001","10001","10001","10001","11110"],
'E':["11111","10000","10000","11110","10000","10000","11111"],
'F':["11111","10000","10000","11110","10000","10000","10000"],
'G':["01110","10001","10000","10111","10001","10001","01111"],
'H':["10001","10001","10001","11111","10001","10001","10001"],
'I':["01110","00100","00100","00100","00100","00100","01110"],
'J':["00111","00010","00010","00010","00010","10010","01100"],
'K':["10001","10010","10100","11000","10100","10010","10001"],
'L':["10000","10000","10000","10000","10000","10000","11111"],
'M':["10001","11011","10101","10101","10001","10001","10001"],
'N':["10001","10001","11001","10101","10011","10001","10001"],
'O':["01110","10001","10001","10001","10001","10001","01110"],
'P':["11110","10001","10001","11110","10000","10000","10000"],
'Q':["01110","10001","10001","10001","10101","10010","01101"],
'R':["11110","10001","10001","11110","10100","10010","10001"],
'S':["01111","10000","10000","01110","00001","00001","11110"],
'T':["11111","00100","00100","00100","00100","00100","00100"],
'U':["10001","10001","10001","10001","10001","10001","01110"],
'V':["10001","10001","10001","10001","10001","01010","00100"],
'W':["10001","10001","10001","10101","10101","10101","01010"],
'X':["10001","10001","01010","00100","01010","10001","10001"],
'Y':["10001","10001","10001","01010","00100","00100","00100"],
'Z':["11111","00001","00010","00100","01000","10000","11111"],
'0':["01110","10001","10011","10101","11001","10001","01110"],
'1':["00100","01100","00100","00100","00100","00100","01110"],
'2':["01110","10001","00001","00010","00100","01000","11111"],
'3':["11111","00010","00100","00010","00001","10001","01110"],
'4':["00010","00110","01010","10010","11111","00010","00010"],
'5':["11111","10000","11110","00001","00001","10001","01110"],
'6':["00110","01000","10000","11110","10001","10001","01110"],
'7':["11111","00001","00010","00100","01000","01000","01000"],
'8':["01110","10001","10001","01110","10001","10001","01110"],
'9':["01110","10001","10001","01111","00001","00010","01100"],
'!':["00100","00100","00100","00100","00100","00000","00100"],
'?':["01110","10001","00001","00010","00100","00000","00100"],
'-':["00000","00000","00000","11111","00000","00000","00000"],
'+':["00000","00100","00100","11111","00100","00100","00000"],
':':["00000","01100","01100","00000","01100","01100","00000"],
'.':["00000","00000","00000","00000","00000","01100","01100"],
',':["00000","00000","00000","00000","01100","00100","01000"],
"'":["01100","00100","01000","00000","00000","00000","00000"],
'/':["00000","00001","00010","00100","01000","10000","00000"],
'@':["01110","10001","10111","10101","10111","10001","01110"],
'>':["01000","01100","01110","01111","01110","01100","01000"],
'<':["00010","00110","01110","11110","01110","00110","00010"],
'^':["00100","01110","11111","00100","00100","00100","00000"],
'=':["00000","11111","00000","11111","00000","00000","00000"],
}

def glyph_tile(ch, col=3):
    t = np.zeros((8, 8), np.uint8)
    g = FONT.get(ch)
    if g is None: return t
    for y in range(7):
        for x in range(5):
            if g[y][x] == '1':
                t[y, x+1] = col; t[y, x+2] = col   # bold
    return t

# ---------------------------------------------------------------- CHR helpers
def tile_bytes(t):
    b = bytearray(16)
    for y in range(8):
        p0 = p1 = 0
        for x in range(8):
            v = int(t[y, x])
            p0 |= (v & 1) << (7 - x); p1 |= ((v >> 1) & 1) << (7 - x)
        b[y] = p0; b[y+8] = p1
    return bytes(b)

class TileSet:
    def __init__(self):
        self.tiles = [None]*256
        self.lookup = {}
        blank = tile_bytes(np.zeros((8,8),np.uint8))
        self.tiles[0] = blank; self.lookup[blank] = 0
        for c in range(0x20, 0x60):
            tb = tile_bytes(glyph_tile(chr(c)))
            self.tiles[c] = tb
            if c != 0x20: self.lookup.setdefault(tb, c)
        self.next = 1
    def add(self, t):
        tb = tile_bytes(t)
        if tb in self.lookup: return self.lookup[tb]
        while self.next < 256 and self.tiles[self.next] is not None:
            self.next += 1
        if self.next >= 256: raise RuntimeError('tile overflow')
        i = self.next; self.tiles[i] = tb; self.lookup[tb] = i
        return i
    def count(self): return sum(1 for t in self.tiles if t is not None)
    def blob(self):
        z = bytes(16)
        return b''.join(t if t is not None else z for t in self.tiles)

def screen_to_nt(ts, img, palmap):
    """img: HxW color idx (0..3), palmap: (H/16)x(W/16). returns list of nametable byte arrays (1024 each)"""
    H, W = img.shape
    assert W == 256 and H % 240 == 0
    nts = []
    for n in range(H // 240):
        nt = bytearray(1024)
        for r in range(30):
            for c in range(32):
                t = img[n*240 + r*8: n*240 + r*8 + 8, c*8:c*8+8]
                nt[r*32 + c] = ts.add(t)
        for ar in range(8):
            for ac in range(8):
                v = 0
                for k, (dr, dc) in enumerate([(0,0),(0,1),(1,0),(1,1)]):
                    rr = n*15 + ar*2 + dr; cc = ac*2 + dc
                    if rr < (n+1)*15 and rr < palmap.shape[0]:
                        v |= (int(palmap[rr, cc]) & 3) << (2*k)
                nt[960 + ar*8 + ac] = v
        nts.append(nt)
    return nts

def put_text(nt, col, row, text):
    for i, ch in enumerate(text):
        nt[row*32 + col + i] = ord(ch)

def rle(data):
    out = bytearray(); i = 0; n = len(data); lit = bytearray()
    def flush():
        nonlocal lit
        while lit:
            chunk = lit[:127]; out.append(len(chunk)); out.extend(chunk); lit = lit[127:]
    while i < n:
        j = i
        while j < n and data[j] == data[i] and j - i < 128: j += 1
        run = j - i
        if run >= 3:
            flush(); out.append(0x80 | (run - 1)); out.append(data[i]); i = j
        else:
            lit.append(data[i]); i += 1
    flush(); out.append(0)
    return bytes(out)

# ---------------------------------------------------------------- drawing helpers
def rect(img, x0, y0, x1, y1, c):  # inclusive-exclusive
    img[max(0,y0):max(0,y1), max(0,x0):max(0,x1)] = c
def frame(img, x0, y0, x1, y1, c, t=2):
    rect(img, x0, y0, x1, y0+t, c); rect(img, x0, y1-t, x1, y1, c)
    rect(img, x0, y0, x0+t, y1, c); rect(img, x1-t, y0, x1, y1, c)
def disc(img, cx, cy, r, c):
    H, W = img.shape
    for y in range(int(cy-r-1), int(cy+r+2)):
        for x in range(int(cx-r-1), int(cx+r+2)):
            if 0 <= x < W and 0 <= y < H and (x-cx)**2 + (y-cy)**2 <= r*r: img[y, x] = c
def text_px(img, x, y, s, c, scale=1):
    for i, ch in enumerate(s):
        g = FONT.get(ch)
        if not g: continue
        for gy in range(7):
            for gx in range(5):
                if g[gy][gx] == '1':
                    for b in range(2):
                        rect(img, x + i*7*scale + (gx+b)*scale, y + gy*scale,
                             x + i*7*scale + (gx+b+1)*scale, y + (gy+1)*scale, c)

def big_letters(img, x, y, s, scale, body=2, hi=3, lo=1, ball=False):
    """Bevelled bold block letters (MM2 style). returns width."""
    cx = x
    for ch in s:
        if ch == ' ':
            cx += 4*scale; continue
        g = FONT[ch]
        m = np.zeros((7*scale, 6*scale), bool)
        for gy in range(7):
            for gx in range(5):
                if g[gy][gx] == '1':
                    m[gy*scale:(gy+1)*scale, gx*scale:(gx+2)*scale] = True
        if ball and ch == 'O':
            m[:] = False
            r = 3.4*scale; cxx = 3*scale - .5; cyy = 3.5*scale - .5
            for yy in range(m.shape[0]):
                for xx in range(m.shape[1]):
                    if (xx-cxx)**2 + (yy-cyy)**2 <= r*r: m[yy, xx] = True
        h, w = m.shape
        for yy in range(h):
            for xx in range(w):
                if not m[yy, xx]: continue
                c = body
                up = yy == 0 or not m[yy-1, xx]; lf = xx == 0 or not m[yy, xx-1]
                dn = yy == h-1 or not m[yy+1, xx]; rt = xx == w-1 or not m[yy, xx+1]
                if up or lf: c = hi
                if dn or rt: c = lo
                if ball and ch == 'O':
                    # soccer ball pattern
                    cxx = 3*scale - .5; cyy = 3.5*scale - .5
                    d = math.hypot(xx-cxx, yy-cyy)
                    c = hi
                    if d < scale*1.0: c = lo
                    for k in range(5):
                        a = k*2*math.pi/5 - math.pi/2
                        px_ = cxx + math.cos(a)*scale*2.7; py_ = cyy + math.sin(a)*scale*2.7
                        if math.hypot(xx-px_, yy-py_) < scale*0.75: c = lo
                    if up or lf or dn or rt: c = lo
                img[y+yy, cx+xx] = c
        cx += w + scale
    return cx - x

# ================================================================= SPRITES
SPR = TileSet()
spr_tiles_used = []

def parse_art(rows, mapping={'.':0,'K':1,'S':2,'J':3,'Y':3,'H':3,'W':3}):
    h = len(rows); w = max(len(r) for r in rows)
    a = np.zeros((h, w), np.uint8)
    for y, r in enumerate(rows):
        r = r.ljust(w, '.')
        for x, ch in enumerate(r): a[y, x] = mapping.get(ch, 0)
    return a

def edge_mask(m):
    m = np.asarray(m) > 0; h, w = m.shape
    e = np.zeros_like(m)
    for y in range(h):
        for x in range(w):
            if m[y, x]:
                for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
                    xx, yy = x+dx, y+dy
                    if xx < 0 or yy < 0 or xx >= w or yy >= h or not m[yy, xx]: e[y, x] = True
    return e

def outline(mask_colors):
    """mask_colors: array with 0 transparent. adds black(1) outline around shape inside the grid"""
    a = mask_colors.copy(); h, w = a.shape
    out = a.copy()
    for y in range(h):
        for x in range(w):
            if a[y, x] != 0:
                edge = False
                for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
                    xx, yy = x+dx, y+dy
                    if xx < 0 or yy < 0 or xx >= w or yy >= h or a[yy, xx] == 0: edge = True
                if edge: out[y, x] = 1
    return out

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sprites_new.py')).read())
BODY_ORDER = ['stand','run1','run2','sstand','srun1','srun2','kick','slide','fall','sit','celeb','dive',
              'rstand','rrun1','rrun2']

def body_art(name):
    """returns (pixels, altmask) where altmask marks W (shorts/socks) pixels"""
    base = name[1:] if (name.startswith('r') and name[1:] in BODY) else name
    rows = BODY[base]
    a = parse_art(rows)
    w = np.array([[ch == 'W' for ch in r.ljust(16, '.')] for r in rows])
    jm = np.array([[ch == 'J' for ch in r.ljust(16, '.')] for r in rows])
    if base != name:       # referee: black/white striped shirt, white shorts
        for x in range(16):
            col = a[:, x]; m = jm[:, x]
            col[m] = 3 if x % 2 == 0 else 1
    return a, w, jm

STYLES = ['mike','bryan','nate','mark','jaimie','chris','michelle','ref','hero','hero2']
STYLE_PAL = [0]*len(STYLES)   # palettes live in the metasprite entries now

def tiles_of(a):
    h, w = a.shape
    return [[a[y:y+8, x:x+8] for x in range(0, w, 8)] for y in range(0, h, 8)]

meta_src = {}   # name -> list of (dx,dy,tile,attr)
def meta_from_art(name, a, ox, oy, pal=0, flip=False):
    ent = []
    rows = tiles_of(a)
    for r, row in enumerate(rows):
        for c, t in enumerate(row):
            if not t.any(): continue
            if flip:
                tid = SPR.add(t[:, ::-1].copy()[:, ::-1])  # store unflipped, use hw flip
                tid = SPR.add(t)
                dx = ox + (len(row)-1-c)*8
                ent.append((dx, oy + r*8, tid, pal | 0x40))
            else:
                tid = SPR.add(t)
                ent.append((ox + c*8, oy + r*8, tid, pal))
    meta_src[name] = ent

HEAD_VIEWS = ['front','back','sidel','sider']
BLONDE = {'mark', 'jaimie'}
def black_hair(a, view):
    """hair (colour 3) -> black, with a short white shine on the upper crown so it reads on dark backgrounds"""
    a = a.copy()
    hair = (a == 3)
    a[hair] = 1
    xs = range(4, 8) if view in ('front', 'back') else range(9, 13)
    for x in xs:
        col = np.nonzero(hair[:, x])[0]
        if len(col) >= 3:
            y = col[0] + 1
            if hair[y, x]: a[y, x] = 3
    return a
for si, st in enumerate(STYLES):
    for vi, v in enumerate(HEAD_VIEWS):
        if st.startswith('hero'):
            a = make_head('hero', 'front', wind=1 if st == 'hero' else 2)
        else:
            a = make_head(st, 'side' if v.startswith('side') else v)
        nm = 'h_%s_%s' % (st, v)
        if st in BLONDE:
            meta_from_art(nm, a, -8, 0, 2, flip=(v == 'sider'))      # palette 2: black / skin / gold
        else:
            meta_from_art(nm, black_hair(a, v), -8, 0, 3, flip=(v == 'sider'))   # palette 3: black / skin / white shine
def meta_body(name, a, altm, jm, flip):
    ent = []
    for r in range(2):
        for c in range(2):
            t = a[r*8:r*8+8, c*8:c*8+8]
            if not t.any(): continue
            wa = altm[r*8:r*8+8, c*8:c*8+8].any(); ja = jm[r*8:r*8+8, c*8:c*8+8].any()
            assert not (wa and ja), (name, r, c, 'tile mixes jersey and shorts')
            pal = 0x04 if wa else 0            # bit 2 = draw with the alt (shorts) palette
            tid = SPR.add(t)
            dx = -8 + ((1 - c) if flip else c) * 8
            ent.append((dx, r*8, tid, pal | (0x40 if flip else 0)))
    meta_src[name] = ent
for bn in BODY_ORDER:
    a, altm, jm = body_art(bn)
    assert a.shape == (16, 16), (bn, a.shape)
    meta_body('b_%s_0' % bn, a, altm, jm, False)
    meta_body('b_%s_1' % bn, a, altm, jm, True)

# small sprites
SMALL = {
'ball0': ["..KKKK..",".KJJJJK.","KJJKKJJK","KJKKKKJK","KJJKKJJK","KKJJJJKK",".KJKKJK.","..KKKK.."],
'ball1': ["..KKKK..",".KKJJKK.","KJJJJJJK","KJJKKJJK","KJKKKKJK","KJJKKJJK",".KJJJJK.","..KKKK.."],
'shadow':["..KKKK..",".KKKKKK.","..KKKK..","........","........","........","........","........"],
'star':  ["...J....","...J....","JJJJJJJ.",".JJJJJ..","..JJJ...",".JJ.JJ..","J.....J.","........"],
'fist':  [".KKKK...","KSSSSK..","KSKSKSK.","KSSSSSK.","KSSSSSK.",".KSSSK..","..KKK...","........"],
'foot':  ["..KK....",".KSSK...",".KSSK...",".KSSKKK.","KKKKKKKK","KKKKKKKK","........","........"],
'arrow': ["JJJJJJJ.",".JJJJJ..","..JJJ...","...J....","........","........","........","........"],
'arrowl':["....J...","...JJ...","..JJJ...",".JJJJ...","..JJJ...","...JJ...","....J...","........"],
}
for k, rows in SMALL.items():
    meta_src['s_'+k] = [(-4, 0, SPR.add(parse_art(rows)), 0)]
BIGBALL_J = [".....KKKKKK.....","...KKJJJJJJKK...","..KJSJJKKJJJJK..",".KJSJJKKKKJJJJK.",".KJJJJKKKKJJJJK.",
 "KJKKJJJKKJJJKKJK","KKKKJJJJJJJJKKKK","KKKJJJJJJJJJJKKK","KJJJJJJJJJJJJJJK","KJJJJKKJJKKJJJJK","KJJJKKKKKKKKJJJK",
 ".KJJKKKKKKKKJJK.",".KJJJKKKKKKJJJK.","..KJJJJJJJJJJK..","...KKJJJJJJKK...",".....KKKKKK....."]
BIGBALL = [r.replace('S', 'J') for r in BIGBALL_J]   # white = colour 3 of sprite palette 3
meta_from_art('bigball', parse_art(BIGBALL), -8, -8, 0)
def big_ball_meta(name, R):
    n = 2 * R; img = np.zeros((n, n), np.uint8)
    for y in range(n):
        for x in range(n):
            dx = abs(x - (R - 0.5)); dy = abs(y - (R - 0.5)); d = (dx*dx + dy*dy) ** 0.5
            if d > R - 0.5: continue
            v = 3
            if d > R - 1.6 - R / 24.0: v = 1
            elif dx * 0.95 + dy < R * 0.30: v = 1                                       # centre patch
            elif ((dx - R*0.58)**2 + (dy - R*0.58)**2) ** 0.5 < R * 0.19: v = 1          # diagonal patches
            elif ((dx)**2 + (dy - R*0.86)**2) ** 0.5 < R * 0.17: v = 1                  # top/bottom patches
            elif ((dx - R*0.86)**2 + (dy)**2) ** 0.5 < R * 0.17: v = 1                  # side patches
            elif abs(dx - dy * 0.0) < 0.6 and R*0.30 < dy < R*0.70: v = 1                # seams
            elif abs(dy) < 0.6 and R*0.30 < dx < R*0.70: v = 1
            img[y, x] = v
    q = img[:R, :R]; ent = []
    for r in range(R // 8):
        for c in range(R // 8):
            t = q[r*8:r*8+8, c*8:c*8+8]
            if not t.any(): continue
            tid = SPR.add(t)
            x0 = -R + c*8; y0 = -R + r*8
            ent.append((x0, y0, tid, 0)); ent.append((-x0 - 8, y0, tid, 0x40))
            ent.append((x0, -y0 - 8, tid, 0x80)); ent.append((-x0 - 8, -y0 - 8, tid, 0xC0))
    meta_src[name] = ent
big_ball_meta('ball32', 16)
big_ball_meta('ball48', 24)
# power bar levels 1..8
BAR = []
for lv in range(1, 9):
    t = np.zeros((8,8), np.uint8)
    t[2, :] = 1; t[6, :] = 1; t[2:7, 0] = 1; t[2:7, 7] = 1
    t[3:6, 1:1+lv*6//8] = 3
    BAR.append(SPR.add(t))
# dust cloud 32x32
cq = np.zeros((32,32), np.uint8)
for (x, y, r) in [(16,16,11),(8,18,7),(24,18,7),(12,9,7),(21,9,7),(10,25,6),(22,25,6),(16,4,4)]:
    for yy in range(32):
        for xx in range(32):
            if (xx-x)**2+(yy-y)**2 <= r*r: cq[yy, xx] = 2
for (x, y) in [(9,7),(13,9),(6,15),(20,12),(24,20),(14,22),(18,6),(26,14)]:
    cq[y, x] = 3; cq[y, x+1] = 3; cq[y+1, x] = 3
cq[edge_mask(cq)] = 1
ent = []
for ty in range(4):
    for tx in range(4):
        t = cq[ty*8:ty*8+8, tx*8:tx*8+8]
        if t.any(): ent.append((-16 + tx*8, -16 + ty*8, SPR.add(t), 0))
meta_src['cloud'] = ent
# splash (16x16)
SPLASH = [
 ["................","................","................","................","................","................","................","................",
  "................","................","......S..S......","...S..SSSS..S...","....SSJJJJSS....","..SSJJJJJJJJSS..",".SJJJJJJJJJJJJS.","JJJJJJJJJJJJJJJJ"],
 ["................","...S.......S....",".....S...S......","..S...S.S...S...","....S.SSS.S.....","......SJS.......",".....SSJSS......","...S.SJJJS.S....",
  "....SJJJJJS.....","..S.SJJJJJS.S...","...SJJJJJJJS....",".SSJJJJJJJJJSS..","SSJJJJJJJJJJJJSS","JJJJJJJJJJJJJJJJ","................","................"],
]
for i, sp in enumerate(SPLASH):
    a = parse_art(sp)
    meta_from_art('splash%d' % i, a, -8, 0, 0)

if SPR.count() > 256: raise SystemExit('too many sprite tiles')
print('sprite tiles used:', SPR.count(), file=sys.stderr)

# ================================================================= BACKGROUNDS
banks = [TileSet() for _ in range(4)]
NT = {}     # name -> bytes (1024 each)

# ---------- FIELD (bank 0), 256x480
W, H = 256, 480
img = np.zeros((H, W), np.uint8)
pm = np.zeros((H//16, W//16), np.uint8)
# surround (color 2) everywhere inside fence, court interior color 0
img[:, :] = 2
CX0, CX1, CY0, CY1 = 40, 216, 48, 432
rect(img, CX0, CY0, CX1, CY1, 0)
L = 1
frame(img, CX0, CY0, CX1, CY1, L, 2)                     # doubles outline
rect(img, 62, CY0, 64, CY1, L); rect(img, 192, CY0, 194, CY1, L)   # singles sidelines
rect(img, 62, 138, 194, 140, L); rect(img, 62, 340, 194, 342, L)   # service lines
rect(img, 127, 138, 129, 342, L)                                    # centre service line
rect(img, 127, CY0, 129, CY0+6, L); rect(img, 127, CY1-6, 129, CY1, L)  # centre marks
# net posts (no net!) at x 26 and 228 on y 240
for px_ in (24, 228):
    rect(img, px_, 230, px_+5, 248, 3); rect(img, px_+1, 231, px_+4, 247, 1)
    rect(img, px_-1, 228, px_+6, 232, 1); rect(img, px_+5, 246, px_+8, 249, 3)
# penalty box (painted) on the left, against the fence
frame(img, 16, 288, 40, 344, L, 2)
rect(img, 16, 296, 22, 336, 3)   # bench
# fence
fence = np.zeros((H, W), bool)
fence[0:32, :] = True; fence[448:480, :] = True; fence[:, 0:16] = True; fence[:, 240:256] = True
for y in range(H):
    for x in range(W):
        if fence[y, x]:
            img[y, x] = 2 if ((x + y) % 8 == 0 or (x - y) % 8 == 0) else 1
for y0 in (0, 448):
    rect(img, 0, y0, 256, y0+2, 2); rect(img, 0, y0+30, 256, y0+32, 2)
    for x0 in range(0, 256, 64): rect(img, x0, y0, x0+3, y0+32, 2)
for x0 in (0, 240):
    rect(img, x0 + (14 if x0 == 0 else 0), 32, x0 + (16 if x0 == 0 else 2), 448, 2)
    for y0 in range(32, 448, 64): rect(img, x0, y0, x0+16, y0+2, 2)
# painted/taped goals on the fence
for y0 in (4, 452):
    frame(img, 96, y0, 160, y0+24, 3, 3)
    for k in range(0, 64, 8):
        img[y0+3:y0+21:2, 96+3+k] = 3 if k % 16 == 0 else img[y0+3:y0+21:2, 96+3+k]
pm[:, :] = 0
pm[0:2, :] = 1; pm[28:30, :] = 1; pm[:, 0] = 1; pm[:, 15] = 1
# The pale court-surround colour 2 must exist in both palettes; fence palette 1 = [bg,dark,wire,tape]
field_nts = screen_to_nt(banks[0], img, pm)
NT['field_a'], NT['field_b'] = field_nts
print('bank0 tiles', banks[0].count(), file=sys.stderr)

# ---------- TITLE (bank 1), 256x480 MM2-style tower pan
img = np.zeros((480, 256), np.uint8); pm = np.zeros((30, 16), np.uint8)
# stars (palette 0 colours 1,2,3)
rs = random.Random(7)
for k in range(70):
    x = rs.randrange(0, 32)*8 + rs.choice((2, 5)); y = rs.randrange(0, 60)*8 + rs.choice((2, 5))
    img[y, x] = rs.choice((1, 2, 3))
# far skyline (palette 3) lower part
for x0 in range(0, 256, 16):
    h = rs.choice((64, 80, 96, 112, 128))
    rect(img, x0, 480 - h, x0+16, 480, 1)
    for wy in range(480 - h + 6, 470, 10):
        for wx in (x0+3, x0+10):
            if rs.random() < 0.45: rect(img, wx, wy, wx+3, wy+4, 3)
for r in range(15, 30):
    pm[r, :] = 3
# the tower (palette 2), x 160..232, roof at y 144
TX0, TX1, TOP = 160, 232, 144
rect(img, TX0, TOP, TX1, 480, 1)
rect(img, TX0, TOP, TX0+4, 480, 2); rect(img, TX1-4, TOP, TX1, 480, 0+1)
for wy in range(TOP + 16, 472, 16):
    for wx in range(TX0 + 8, TX1 - 8, 16):
        lit = rs.random() < 0.6
        rect(img, wx, wy, wx+8, wy+8, 3 if lit else 2)
        rect(img, wx, wy+6, wx+8, wy+8, 2)
rect(img, TX0 - 4, TOP - 6, TX1 + 4, TOP, 2)     # roof ledge
rect(img, TX0+28, TOP - 30, TX0+31, TOP - 6, 2)  # antenna
img[TOP-32:TOP-30, TX0+28:TX0+31] = 3
for r in range(0, 30):
    for c in range(TX0//16 - 1, TX1//16 + 1):
        if r*16 + 15 >= TOP - 34: pm[r, c] = 2
# logo frame (palette 1) rows 1..10
rect(img, 8, 8, 248, 100, 0)
frame(img, 10, 10, 246, 98, 2, 2); frame(img, 14, 14, 242, 94, 1, 2)
w1 = big_letters(img, 0, 0, 'LIMPIE', 4) if False else None
# measure widths
tmp = np.zeros((40, 400), np.uint8)
wl = big_letters(tmp, 0, 0, 'LIMPIE', 4); wf = big_letters(tmp, 0, 0, 'FOOT', 4, ball=True)
big_letters(img, (256 - wl)//2, 20, 'LIMPIE', 4)
big_letters(img, (256 - wf)//2, 58, 'FOOT', 4, ball=True)
for r in range(0, 7): pm[r, :] = 1
# re-check tower doesn't overlap logo palette rows; tower palette set above only near tower
for r in range(0, 7): pm[r, :] = 1
img_title = img
nts = screen_to_nt(banks[1], img, pm)
put_text(nts[0], 4, 21, '')
NT['title_a'], NT['title_b'] = nts
print('bank1 tiles', banks[1].count(), file=sys.stderr)

# ---------- SELECT (bank 3): green pitch with mowing stripes, white "line" frames
img = np.zeros((240, 256), np.uint8); pm = np.zeros((15, 16), np.uint8)
TEXT_ROWS = (1, 12, 22, 24, 26, 28)
for y in range(240):
    if (y // 16) % 2 == 1 and (y // 8) not in TEXT_ROWS: img[y, :] = 1
frame(img, 4, 4, 252, 236, 2, 2)
SLOTS = [(32, 88), (96, 88), (160, 88), (224, 88), (64, 168), (128, 168), (192, 168)]
for (sx, sy) in SLOTS:
    frame(img, sx - 28, sy - 52, sx + 28, sy + 18, 2, 2)
    rect(img, sx - 20, sy + 2, sx + 20, sy + 4, 2)     # little floor line
for r in TEXT_ROWS:
    for y in range(r * 8, r * 8 + 8):
        for x in range(8, 248):
            if img[y, x] == 1: img[y, x] = 0
pm[0:2, :] = 3; pm[13, :] = 1; pm[14, :] = 2
nts = screen_to_nt(banks[3], img, pm)
put_text(nts[0], 6, 1, 'CHOOSE YOUR SQUAD')
NT['select'] = nts[0]

# ---------- BANNER + GOAL + BRIDGE (bank 2)
def crowd(img, y0, y1):
    rr = random.Random(99)
    pat = []
    for v in range(4):
        t = np.zeros((16, 16), np.uint8)
        for (hx, hy) in ((4, 4), (12, 4), (8, 11), (0, 11)):
            c = rr.choice((1, 2, 3))
            disc(t, hx, hy + 1, 3, 1)
            disc(t, hx, hy, 2.2, 2)
            t[hy-2:hy, max(0,hx-2):hx+3] = rr.choice((1, 3))
            rect(t, hx-3, hy+3, hx+4, hy+6, c)
        pat.append(t)
    for y in range(y0, y1, 16):
        for x in range(0, 256, 16):
            img[y:y+16, x:x+16] = pat[rr.randrange(4)]
img = np.zeros((240, 256), np.uint8); pm = np.zeros((15, 16), np.uint8)
crowd(img, 0, 64); crowd(img, 176, 240)
rect(img, 0, 64, 256, 66, 3); rect(img, 0, 174, 256, 176, 3)
pm[0:4, :] = 0; pm[4:11, :] = 3; pm[11:15, :] = 0
NT['banner'] = screen_to_nt(banks[2], img, pm)[0]
# GOAL scene: crowd (pal0) / black banner band (pal1) / chain-link close-up with taped goal (pal2) / court (pal3)
img2 = np.zeros((240, 256), np.uint8); pm2 = np.zeros((15, 16), np.uint8)
crowd(img2, 0, 48)
rect(img2, 0, 46, 256, 48, 3)
tmp = np.zeros((40, 400), np.uint8); wg = big_letters(tmp, 0, 0, 'GOAL!!', 4)
big_letters(img2, (256 - wg)//2, 52, 'GOAL!!', 4)
# fence close-up y 112..199
rect(img2, 0, 112, 256, 200, 1)
for y in range(116, 200):
    for x in range(256):
        if (x + y) % 16 in (0, 1) or (x - y) % 16 in (0, 1): img2[y, x] = 2
rect(img2, 0, 112, 256, 116, 2)                     # top rail
for x0 in (0, 120, 248): rect(img2, x0, 112, x0 + 8, 200, 2)   # fence poles
rect(img2, 4, 112, 6, 200, 1); rect(img2, 124, 112, 126, 200, 1); rect(img2, 252, 112, 254, 200, 1)
# taped goal: tape 4px, x 56..200, top y 124, down to ground
rect(img2, 56, 124, 200, 128, 3); rect(img2, 56, 124, 60, 200, 3); rect(img2, 196, 124, 200, 200, 3)
rect(img2, 120, 128, 136, 200, 1)                     # (no centre pole inside the goal)
for y in range(128, 200):
    for x in range(120, 136):
        if (x + y) % 16 in (0, 1) or (x - y) % 16 in (0, 1): img2[y, x] = 2
# court in front, y 200..239: green (1) with white baseline (3)
rect(img2, 0, 200, 256, 240, 1); rect(img2, 0, 204, 256, 206, 3)
pm2[0:3, :] = 0; pm2[3:7, :] = 1; pm2[7:12, :] = 2; pm2[12:15, :] = 3
NT['goal'] = screen_to_nt(banks[2], img2, pm2)[0]
# bridge scene: sky universal; palettes: 0 sky/clouds+text, 1 steel, 2 land, 3 water
img = np.zeros((240, 256), np.uint8); pm = np.zeros((15, 16), np.uint8)
for (cx_, cy_, r_) in ((40, 70, 9), (52, 66, 11), (66, 72, 8), (190, 40, 8), (204, 36, 11), (218, 42, 8)):
    disc(img, cx_, cy_, r_, 2); disc(img, cx_ - 2, cy_ - 2, r_ - 3, 1 if False else 2)
for y in range(80, 240):
    pass
# distant hills (palette 2 colour 1) y 96..136
for x in range(96):
    h = int(112 + 10*math.sin(x/23.0) + 6*math.sin(x/9.0))
    rect(img, x, h, x+1, 136, 1)
# left river bank / road (palette 2)
rect(img, 0, 136, 96, 160, 2); rect(img, 0, 136, 96, 140, 3)
for x in range(96):
    pass
rect(img, 0, 160, 80, 176, 2)
# river (palette 3) from y 176
rect(img, 0, 176, 256, 240, 1)
rs = random.Random(5)
for y in range(180, 240, 8):
    for x in range(rs.randrange(0, 16), 256, 24):
        rect(img, x, y, x+8, y+1, 2)
rect(img, 80, 160, 96, 176, 1)
# steel truss bridge (palette 1): deck y 128..144, truss up to y 80
DECK = 128
rect(img, 96, DECK, 256, DECK + 8, 1); rect(img, 96, DECK + 8, 256, DECK + 12, 2)
rect(img, 96, DECK - 4, 256, DECK - 2, 3)                   # rail
rect(img, 96, 80, 256, 84, 1)                                # top chord
for x0 in range(96, 256, 32):
    for t in range(48):
        img[80 + t, x0 + t*32//48 : x0 + t*32//48 + 2] = 1
        img[80 + t, x0 + 32 - t*32//48 : x0 + 34 - t*32//48] = 3
    rect(img, x0, 80, x0+3, DECK, 1)
for x0 in (120, 216):
    rect(img, x0, DECK + 12, x0 + 16, 240, 1); rect(img, x0 + 12, DECK + 12, x0 + 16, 240, 3)
pm[:, :] = 0
pm[5:8, 6:16] = 1                    # truss rows 80..127 over cols 96..255
pm[8, 6:16] = 1                      # deck row 128..143
pm[7:10, 0:6] = 2; pm[8:11, 0:6] = 2
pm[9:11, 6:16] = 1; pm[11:15, :] = 3
pm[9, 0:5] = 2; pm[10, 0:5] = 2
for r in range(11, 15):
    for c in range(16):
        pm[r, c] = 3
for r in range(9, 15):
    for c in (7, 13):
        pm[r, c] = 1 if r < 11 else 1
NT['bridge'] = screen_to_nt(banks[2], img, pm)[0]
print('bank2 tiles', banks[2].count(), 'bank3', banks[3].count(), file=sys.stderr)

# ---------- palettes (32 bytes each)
SPRPAL = [0x0F,0x0F,0x37,0x16, 0x0F,0x0F,0x37,0x12, 0x0F,0x0F,0x37,0x28, 0x0F,0x0F,0x37,0x30]   # SP3: black/light skin+blonde/white (shorts, ball, ref, GK jersey)
def P(bg): 
    b = []
    for p in bg: b += p
    s = list(SPRPAL)
    for i in range(4): s[i*4] = bg[0][0]
    return b + s
PALS = {
 'field':  P([[0x1A,0x30,0x19,0x00],[0x1A,0x0C,0x10,0x30],[0x1A,0x30,0x19,0x00],[0x1A,0x0F,0x16,0x30]]),
 'title':  P([[0x01,0x01,0x11,0x30],[0x01,0x02,0x21,0x30],[0x01,0x00,0x10,0x38],[0x01,0x0C,0x1C,0x27]]),
 'select': P([[0x19,0x1A,0x30,0x30],[0x19,0x1A,0x30,0x26],[0x19,0x1A,0x30,0x31],[0x19,0x1A,0x30,0x38]]),
 'banner': P([[0x0F,0x27,0x07,0x16],[0x0F,0x06,0x16,0x36],[0x0F,0x00,0x10,0x30],[0x0F,0x00,0x10,0x30]]),
 'goal':   P([[0x0F,0x27,0x07,0x16],[0x0F,0x16,0x27,0x30],[0x0F,0x09,0x10,0x30],[0x0F,0x1A,0x19,0x30]]),
 'bridge': P([[0x11,0x31,0x30,0x30],[0x11,0x0F,0x00,0x10],[0x11,0x19,0x29,0x07],[0x11,0x01,0x21,0x30]]),
}
# sky text colour 3 white; bridge sprite palette 1 = water splash
PALS['bridge'][16+4:16+8] = [0x11, 0x0F, 0x30, 0x21]

# ---------------------------------------------------------------- CHR output
chr_out = bytearray()
for b in banks:
    chr_out += b.blob() + SPR.blob()
assert len(chr_out) == 32768

# ================================================================= MUSIC
NOTE_NAMES = {'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11,'BB':10,'EB':3,'AB':8}
def note_num(s):  # C1 = 0
    s = s.upper()
    n = s[:-1]; o = int(s[-1])
    return (o - 1)*12 + NOTE_NAMES[n]
PERIODS = []
for n in range(96):
    f = 32.703 * 2 ** (n/12.0)
    p = int(round(1789773/(16*f) - 1))
    PERIODS.append(max(8, min(0x7FF, p)))

def seq(text, unit):
    out = []
    for tok in text.split():
        nm, d = tok.split('/')
        frames = int(round(float(d)*unit))
        n = 0x60 if nm.lower() == 'r' else note_num(nm)
        while frames > 0:
            f = min(frames, 255); out += [n, f]; frames -= f
            if n != 0x60 and frames > 0: n = 0x60  # tie as rest (simple)
    return out

CH = {'C':['C','E','G'],'F':['F','A','C'],'G':['G','B','D'],'AM':['A','C','E'],'DM':['D','F','A'],
      'EM':['E','G','B'],'E':['E','G#','B'],'BB':['A#','D','F'],'GM':['G','A#','D'],'D':['D','F#','A']}
def bass_from(chords, unit, half=8, pat=(3, 4, 3, 4)):
    s = []
    for c in chords:
        root = CH[c][0]
        for k in range(4):
            s.append('%s%d/%d' % (root, pat[k], half//4))
    return seq(' '.join(s), unit)
def arp_from(chords, unit, half=8, octv=4):
    s = []
    for c in chords:
        t = CH[c]
        for k in range(half):
            s.append('%s%d/1' % (t[[0,1,2,1][k % 4]], octv))
    return seq(' '.join(s), unit)
def drums(pattern, bars, unit):
    out = []
    m = {'K': 0xCC, 'S': 0xA6, 'h': 0x41, 'H': 0x52, 'C': 0xB3, '.': None}
    cur = None
    for _ in range(bars):
        for ch in pattern:
            v = m[ch]
            if v is None:
                if out: out[-1] += unit
                else: out += [0x60, unit]
            else: out += [v, unit]
    # merge durations > 255 not needed (unit small)
    return out
def tri(s): return [b + 12 if (i % 2 == 0 and b != 0x60) else b for i, b in enumerate(s)]

SONGS = {}
U = 6
lead = ("C5/2 C5/1 E5/1 G5/2 E5/2 A5/2 G5/2 E5/2 C5/2 "
        "D5/2 D5/1 F5/1 A5/2 F5/2 G5/4 r/4 "
        "E5/2 E5/1 G5/1 C6/2 B5/2 A5/2 G5/2 F5/2 E5/2 "
        "D5/2 G5/2 F5/2 D5/2 C5/6 r/2 "
        "C5/2 C5/1 E5/1 G5/2 E5/2 A5/2 G5/2 E5/2 C5/2 "
        "D5/2 D5/1 F5/1 A5/2 F5/2 G5/4 r/4 "
        "A5/2 A5/1 A5/1 G5/2 F5/2 E5/2 F5/2 G5/2 A5/2 "
        "G5/2 E5/2 D5/2 B4/2 C5/4 G4/2 B4/2 "
        "F5/3 F5/1 A5/2 F5/2 E5/3 E5/1 G5/2 E5/2 "
        "D5/3 D5/1 F5/2 D5/2 C5/2 E5/2 G5/4 "
        "F5/3 F5/1 A5/2 C6/2 B5/3 A5/1 G5/2 B5/2 "
        "C6/4 G5/2 E5/2 D5/4 G4/4")
chords = ['C','C','F','G','C','F','G','C','C','C','F','G','F','C','G','C','F','C','G','C','F','G','C','G']
SONGS['game'] = dict(ch=[seq(lead, U), arp_from(chords, U, 8, 4), tri(bass_from(chords, U, 8, (2,3,2,3))),
                     drums('K.h.S.hhK.hKS.hH', 12, U)],
                     inst=[(0x80|0x0A, 0x24), (0x00|0x04, 0x13), (0, 0), (0, 0x02)], loop=True)
U = 8
tlead = ("A4/4 C5/4 E5/4 A5/4 G5/6 F5/2 E5/4 D5/4 F5/4 E5/4 D5/4 C5/4 B4/8 E5/8 "
         "A4/4 C5/4 E5/4 A5/4 B5/6 C6/2 B5/4 G5/4 A5/4 G5/4 F5/4 E5/4 A5/16")
tch = ['AM','AM','G','G','F','F','E','E','AM','AM','G','G','F','F','AM','AM']
SONGS['title'] = dict(ch=[seq(tlead, U), arp_from(tch, U, 8, 4), tri(bass_from(tch, U, 8, (2,2,3,2))),
                      drums('K.......S.......', 8, U)],
                      inst=[(0x40|0x0B, 0x36), (0x80|0x04, 0x12), (0, 0), (0, 0x02)], loop=True)
U = 6
slead = ("F5/2 A5/2 C6/2 A5/2 F5/2 A5/2 C6/4 A#5/2 A5/2 G5/2 F5/2 G5/4 r/4 "
         "G5/2 A#5/2 D6/2 A#5/2 G5/2 A#5/2 D6/4 C6/2 A#5/2 A5/2 G5/2 F5/4 r/4")
sch = ['F','F','BB','C','GM','GM','C','F']
SONGS['select'] = dict(ch=[seq(slead, U), arp_from(sch, U, 8, 4), tri(bass_from(sch, U, 8, (2,3,2,3))),
                       drums('K.h.S.h.K.h.S.hh', 4, U)],
                       inst=[(0x40|0x09, 0x25), (0x00|0x04, 0x13), (0, 0), (0, 0x02)], loop=True)
U = 6
glead = "G4/2 C5/2 E5/2 G5/6 E5/2 G5/8 F5/2 A5/2 C6/4 B5/2 G5/2 C6/16 r/4"
gharm = "E4/2 G4/2 C5/2 E5/6 C5/2 E5/8 C5/2 F5/2 A5/4 G5/2 D5/2 E5/16 r/4"
gbass = "C3/2 C3/2 C3/2 C3/6 C3/2 C3/8 F2/4 F2/4 G2/4 G2/4 C3/16 r/4"
SONGS['goal'] = dict(ch=[seq(glead, U), seq(gharm, U), tri(seq(gbass, U)),
                     drums('C.S.S.S.....S.S.K.S.K.S.K.S.C...........', 1, U)],
                     inst=[(0x80|0x0C, 0x48), (0x40|0x08, 0x46), (0, 0), (0, 0x02)], loop=False)
vlead = ("C5/3 C5/1 C5/2 G5/2 E5/4 C5/4 D5/3 D5/1 D5/2 A5/2 F5/4 D5/4 "
         "E5/3 E5/1 E5/2 C6/2 B5/2 A5/2 G5/2 F5/2 E5/4 D5/4 C5/8")
vch = ['C','C','F','F','C','G','G','C']
SONGS['victory'] = dict(ch=[seq(vlead, U), arp_from(vch, U, 8, 4), tri(bass_from(vch, U, 8, (2,3,2,3))),
                       drums('K.hhS.h.K.hhS.SS', 4, U)],
                       inst=[(0x80|0x0B, 0x36), (0x40|0x05, 0x13), (0, 0), (0, 0x02)], loop=True)
SONG_ORDER = ['title', 'select', 'game', 'goal', 'victory']

# ================================================================= SFX
def sfx_sq(frames):   # list of (duty, vol, period)
    out = [1, len(frames)]
    for d, v, p in frames: out += [(d << 6) | 0x30 | v, p & 0xFF, (p >> 8) | 0x08]
    return out
def sfx_nz(frames):   # list of (vol, period)
    out = [3, len(frames)]
    for v, p in frames: out += [0x30 | v, p, 0x08]
    return out
def per(f): return int(1789773/(16*f) - 1)
SFX = {}
SFX['kick'] = sfx_nz([(15-2*i, 10 + (i>2)) for i in range(7)])
SFX['fence'] = sfx_nz([(max(1, int((13 - i*0.45) * (1.0 if i % 2 == 0 else 0.45))), [3, 6, 4, 7, 5, 8][i % 6] ) for i in range(28)])
SFX['whistle'] = sfx_sq([(2, 12 if i < 26 else 12 - (i-26)*2, per(2400) + (3 if (i//2) % 2 else -3)) for i in range(32)])
SFX['tackle'] = sfx_nz([(15 - i, 13 + (i > 4)) for i in range(12)])
SFX['steal'] = sfx_sq([(2, 10 - i, per(600 + i*150)) for i in range(8)])
SFX['punch'] = sfx_nz([(14 - 2*i, 9) for i in range(6)])
SFX['beep'] = sfx_sq([(2, 9 - i, per(1200)) for i in range(5)])
SFX['unlock'] = sfx_sq([(2, 11 - (i % 6), per([523, 659, 784, 1047, 784, 1047][i // 6])) for i in range(36)])
SFX['splash'] = sfx_nz([(max(0, 14 - i//3), 3 + i//6) for i in range(40)])
SFX['catch'] = sfx_sq([(1, 11 - i, per(300 - i*10)) for i in range(8)])
SFX['power'] = sfx_sq([(2, 10, per(900 + i*90)) for i in range(10)])
SFX['pick'] = sfx_sq([(2, 12 - i, per(880 if i < 4 else 1320)) for i in range(10)])
SFX_ORDER = list(SFX.keys())

# ================================================================= DPCM voice
DMC_RATES = [4181.71,4709.93,5264.04,5593.04,6257.95,7046.35,7919.35,8363.42,9419.86,11186.1,12604.0,13982.6,16884.6,21306.8,24858.0,33143.9]
def load_wav(path):
    w = wave.open(path); n = w.getnframes(); sr = w.getframerate()
    d = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64) / 32768.0
    if w.getnchannels() == 2: d = d.reshape(-1, 2).mean(1)
    return d, sr
def dpcm(path, rate_idx, maxlen=4081):
    d, sr = load_wav(path)
    # trim silence
    thr = 0.02; idx = np.where(np.abs(d) > thr)[0]
    d = d[max(0, idx[0]-100): idx[-1]+200]
    tr = DMC_RATES[rate_idx]
    n = int(len(d) * tr / sr)
    x = np.interp(np.linspace(0, len(d)-1, n), np.arange(len(d)), d)
    # simple high-pass + compression
    x = x - np.convolve(x, np.ones(64)/64, mode='same')
    x = x / (np.max(np.abs(x)) + 1e-9)
    x = np.tanh(x * 2.2) / np.tanh(2.2)
    target = 64 + x * 60
    bits = []; lvl = 64
    for t in target:
        if t > lvl: bits.append(1); lvl = min(126, lvl + 2)
        else: bits.append(0); lvl = max(0, lvl - 2) if lvl >= 2 else lvl
    while len(bits) % 8: bits.append(len(bits) & 1)
    by = bytearray()
    for i in range(0, len(bits), 8):
        v = 0
        for k in range(8): v |= bits[i+k] << k
        by.append(v)
    # length must be 16n+1
    L = len(by)
    L2 = ((L - 1 + 15)//16)*16 + 1
    by += bytes([0x55]) * (L2 - L)
    if len(by) > maxlen: by = by[:maxlen]
    return bytes(by)

VOICE_RATE = int(os.environ.get('LF_DMC_RATE', '8'))
voices = [dpcm(os.path.join(WORK, 'welcome.wav'), VOICE_RATE), dpcm(os.path.join(WORK, 'winner.wav'), VOICE_RATE)]
print('voice bytes', [len(v) for v in voices], file=sys.stderr)

# ================================================================= OUTPUT
def bytes_line(b):
    lines = []
    b = list(b)
    for i in range(0, len(b), 32):
        lines.append('  .byte ' + ','.join('$%02X' % (v & 0xFF) for v in b[i:i+32]))
    return '\n'.join(lines)

S = ['; generated by gen_assets.py', '.segment "RODATA"']
H = ['/* generated by gen_assets.py */', '#ifndef ASSETS_H', '#define ASSETS_H']
NT_BANK = dict((k, 2) for k in NT)
for name, nt in NT.items():
    S.append('.segment "BANK%d"' % NT_BANK[name])
    S.append('.export _nt_%s' % name); S.append('_nt_%s:' % name); S.append(bytes_line(rle(nt)))
    H.append('extern const unsigned char nt_%s[];' % name)
S.append('.segment "RODATA"')
for name, p in PALS.items():
    S.append('.export _pal_%s' % name); S.append('_pal_%s:' % name); S.append(bytes_line(p))
    H.append('extern const unsigned char pal_%s[32];' % name)
# metasprites
for name, ent in meta_src.items():
    S.append('ms_%s:' % name)
    b = []
    for (dx, dy, t, a) in ent: b += [dx & 0xFF, dy & 0xFF, t, a]
    b.append(0x80)
    S.append(bytes_line(b))
S.append('.export _head_meta'); S.append('_head_meta:')
for st in STYLES:
    for v in HEAD_VIEWS: S.append('  .word ms_h_%s_%s' % (st, v))
H.append('extern const unsigned char* const head_meta[];')
S.append('.export _body_meta'); S.append('_body_meta:')
for bn in BODY_ORDER:
    S.append('  .word ms_b_%s_0, ms_b_%s_1' % (bn, bn))
H.append('extern const unsigned char* const body_meta[];')
for i, bn in enumerate(BODY_ORDER): H.append('#define FR_%s %d' % (bn.upper(), i))
S.append('.export _frame_hdx, _frame_hdy'); S.append('_frame_hdx:')
S.append(bytes_line([BODY_HEAD.get(bn if bn in BODY_HEAD else bn[1:], (0, 0))[0] for bn in BODY_ORDER]))
S.append('_frame_hdy:')
S.append(bytes_line([BODY_HEAD.get(bn if bn in BODY_HEAD else bn[1:], (0, 0))[1] for bn in BODY_ORDER]))
H.append('extern const signed char frame_hdx[]; extern const signed char frame_hdy[];')
S.append('.export _style_pal'); S.append('_style_pal:'); S.append(bytes_line(STYLE_PAL))
H.append('extern const unsigned char style_pal[];')
for k in list(SMALL.keys()) + ['cloud', 'splash0', 'splash1', 'bigball', 'ball32', 'ball48']:
    S.append('.export _ms_%s' % k); S.append('_ms_%s = ms_%s' % (k, ('s_' + k) if k in SMALL else k))
    H.append('extern const unsigned char ms_%s[];' % k)
S.append('.export _bar_tiles'); S.append('_bar_tiles:'); S.append(bytes_line(BAR))
H.append('extern const unsigned char bar_tiles[];')
for i, st in enumerate(STYLES): H.append('#define ST_%s %d' % (st.upper(), i))
# music
S.append('.export _song_table'); S.append('_song_table:')
for s in SONG_ORDER: S.append('  .word song_%s' % s)
for si, s in enumerate(SONG_ORDER):
    song = SONGS[s]
    S.append('song_%s:' % s)
    for c in range(4):
        S.append('  .word song_%s_c%d' % (s, c))
        d, dec = song['inst'][c]
        S.append('  .byte $%02X,$%02X' % (d, dec))
    for c in range(4):
        S.append('song_%s_c%d:' % (s, c))
        S.append(bytes_line(song['ch'][c] + ([0xFF] if song['loop'] else [0xFE])))
    H.append('#define SONG_%s %d' % (s.upper(), si))
S.append('.export _sfx_table'); S.append('_sfx_table:')
for s in SFX_ORDER: S.append('  .word sfx_%s' % s)
for i, s in enumerate(SFX_ORDER):
    S.append('sfx_%s:' % s); S.append(bytes_line(SFX[s])); H.append('#define SFX_%s %d' % (s.upper(), i))
S.append('.export _period_lo, _period_hi')
S.append('_period_lo:'); S.append(bytes_line([p & 0xFF for p in PERIODS]))
S.append('_period_hi:'); S.append(bytes_line([p >> 8 for p in PERIODS]))
# DPCM
S.append('.segment "DMC"')
S.append('.export _voice_addr, _voice_len, _voice_rate')
for i, v in enumerate(voices):
    S.append('.align 64'); S.append('voice%d:' % i); S.append(bytes_line(v))
S.append('.segment "RODATA"')
S.append('_voice_addr: .byte ' + ','.join('<((voice%d - $C000) / 64)' % i for i in range(len(voices))))
S.append('_voice_len: .byte ' + ','.join('$%02X' % ((len(v) - 1)//16) for v in voices))
S.append('_voice_rate: .byte ' + ','.join('$%02X' % VOICE_RATE for v in voices))
S.append('.segment "CHARS"'); S.append('.incbin "chr.bin"')
H.append('#endif')
open(os.path.join(WORK, 'assets.s'), 'w').write('\n'.join(S) + '\n')
open(os.path.join(WORK, 'assets.h'), 'w').write('\n'.join(H) + '\n')
open(os.path.join(WORK, 'chr.bin'), 'wb').write(chr_out)
dmc_total = sum(((len(v) + 63)//64)*64 for v in voices)
open(os.path.join(WORK, 'dmc_size.txt'), 'w').write(str(dmc_total))
# previews
try:
    from PIL import Image
    NESPAL = None
except Exception:
    pass
print('ok', file=sys.stderr)
