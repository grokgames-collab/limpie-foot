# Close-up character sheet using the real CHR, metasprites and the FCEUX NES palette.
import re, sys
from PIL import Image, ImageDraw
pal_raw = open('/usr/share/fceux/palettes/FCEUX.pal', 'rb').read()
NES = [tuple(pal_raw[i*3:i*3+3]) for i in range(64)]
chr_ = open('work/chr.bin', 'rb').read(); spr = chr_[0x1000:0x2000]
asm = open('work/assets.s').read()
metas = {m[0]: [int(v.strip()[1:], 16) for v in m[1].split(',')] for m in re.findall(r'^ms_(\w+):\n  \.byte ([^\n]+)', asm, re.M)}
hdx = [int(v.strip()[1:], 16) for v in re.search(r'_frame_hdx:\n  \.byte ([^\n]+)', asm).group(1).split(',')]
hdy = [int(v.strip()[1:], 16) for v in re.search(r'_frame_hdy:\n  \.byte ([^\n]+)', asm).group(1).split(',')]
hdx = [v - 256 if v > 127 else v for v in hdx]
ORDER = ['stand','run1','run2','sstand','srun1','srun2','kick','slide','fall','sit','celeb','dive','rstand','rrun1','rrun2']
SP = {0: [0x0F, 0x0F, 0x37, 0x16], 1: [0x0F, 0x0F, 0x37, 0x12], 2: [0x0F, 0x0F, 0x37, 0x28], 3: [0x0F, 0x0F, 0x37, 0x30]}
def tile(i):
    t = spr[i*16:(i+1)*16]
    return [[((t[y] >> (7-x)) & 1) | (((t[y+8] >> (7-x)) & 1) << 1) for x in range(8)] for y in range(8)]
def draw_meta(im, name, ox, oy, pal, alt=3):
    v = metas[name]
    for j in range(0, len(v) - 1, 4):
        dx, dy, t, a = v[j:j+4]
        dx = dx - 256 if dx > 127 else dx; dy = dy - 256 if dy > 127 else dy
        px = tile(t)
        for y in range(8):
            for x in range(8):
                c = px[y][7-x if a & 0x40 else x]
                pp = alt if a & 4 else (pal if pal is not None else a & 3)
                if c: im.putpixel((ox+dx+x, oy+dy+y), NES[SP[pp][c]])
def draw_char(im, x, y, style, fr, view, kit, alt=3):
    fi = ORDER.index(fr)
    vname = ['front', 'back', 'sidel', 'sider'][view]
    dx = hdx[fi] if view != 3 else -hdx[fi]
    draw_meta(im, 'h_%s_%s' % (style, vname), x + dx, y - 32 + hdy[fi], None)
    draw_meta(im, 'b_%s_%d' % (fr, 1 if view == 3 else 0), x, y - 16, kit, alt)
STY = ['mike','bryan','nate','mark','jaimie','chris','michelle','jaimie:gk','mark:gk','ref']
FR = [('stand',0),('stand',1),('sstand',2),('sstand',3),('srun1',2),('srun2',2),('run1',0),('run2',0),('kick',2),('slide',2),('fall',2),('celeb',0),('sit',3),('dive',2)]
W, Hh = 34, 40
im = Image.new('RGB', (W * len(FR) + 8, Hh * len(STY) + 24), NES[0x1A])
for r, st0 in enumerate(STY):
    for c, (fr, vw) in enumerate(FR):
        st = st0
        kit = 0 if r % 2 == 0 else 1
        alt = 3
        if st == 'ref': kit = 3
        if st.endswith(':gk'): st = st[:-3]; alt = kit; kit = 3
        if st == 'ref': fr = {'stand': 'rstand', 'sstand': 'rstand', 'run1': 'rrun1', 'run2': 'rrun2', 'srun1': 'rrun1', 'srun2': 'rrun2'}.get(fr, 'rstand'); vw = min(vw, 1) if vw < 2 else 0
        draw_char(im, 4 + c * W + 17, 4 + r * Hh + 36, st, fr, vw, kit, alt)
# ball + shadow + roll frame
for i, nm in enumerate(['ball0', 'ball1']):
    bx_, by_ = 8 + i * 14, im.height - 12
    draw_meta(im, 's_shadow', bx_, by_ + 7, None); draw_meta(im, 's_' + nm, bx_, by_, 3)
im = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
im.save(sys.argv[1] if len(sys.argv) > 1 else 'shots/sprite_closeup.png')
print('ok', im.size)
