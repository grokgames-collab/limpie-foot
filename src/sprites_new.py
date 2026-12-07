# ---- Technos-style chibi heads (16x16) and bodies (16x8) ----
# colours: 1 black outline, 2 skin, 3 hair (brown / blonde by palette). Black hair = 1.
FACE_FRONT = [
"................",
"................",
"................",
"....SSSSSSSS....",
"...SSSSSSSSSS...",
"..SSSSSSSSSSSS..",
"..SSSSSSSSSSSS..",
".SSSSSSSSSSSSSS.",
".SSSSSSSSSSSSSS.",
"SSSSSSSSSSSSSSSS",
"SSSSSSSSSSSSSSSS",
".SSSSSSSSSSSSSS.",
".SSSSSSSSSSSSSS.",
"..SSSSSSSSSSSS..",
"...SSSSSSSSSS...",
".....SSSSSS.....",
]
FACE_SIDE = [  # facing left
"................",
"................",
"................",
".....SSSSSSSS...",
"....SSSSSSSSSS..",
"...SSSSSSSSSSSS.",
"..SSSSSSSSSSSSS.",
".SSSSSSSSSSSSSSS",
".SSSSSSSSSSSSSSS",
"SSSSSSSSSSSSSSSS",
".SSSSSSSSSSSSSSS",
".SSSSSSSSSSSSSS.",
"..SSSSSSSSSSSSS.",
"..SSSSSSSSSSSS..",
"...SSSSSSSSSS...",
".....SSSSSSS....",
]
# front hair overlays: H = hair, S = force skin, . = keep
HAIR = {
'mike': [  # brown, swept bangs
"................",
"....HHHHHHH.....",
"...HHHHHHHHHH...",
"..HHHHHHHHHHHH..",
"..HHHHHHHHHHHH..",
".HHHHHHHHHHHHHH.",
".HHHHHHHHSSSHHH.",
".HHHHHSSSSSSSHH.",
".HHH........SHH.",
],
'bryan': [  # black spiky
"..H...H..H...H..",
"..HH.HHHHHH.HH..",
"..HHHHHHHHHHHH..",
".HHHHHHHHHHHHHH.",
".HHHHHHHHHHHHHH.",
".HHHHHHHHHHHHHH.",
".HHSHHSSSSHHSHH.",
".HH..........HH.",
],
'nate': [  # brown buzz cut, high hairline
"................",
"................",
"................",
"....HHHHHHHH....",
"...HHHHHHHHHH...",
"..HHHHHHHHHHHH..",
"..HSSSSSSSSSSH..",
],
'mark': [  # blonde flat-top pompadour
"..HHHHHHHHHHHH..",
"..HHHHHHHHHHHH..",
"..HHHHHHHHHHHH..",
"..HHHHHHHHHHHH..",
"..HHHHHHHHHHHH..",
".HHHHHHHHHHHHHH.",
".HHSSSSSSSSSSHH.",
".HS..........SH.",
],
'jaimie': [  # black curly / big hair
"...HH.HHHH.HH...",
"..HHHHHHHHHHHH..",
".HHHHHHHHHHHHHH.",
"HHHHHHHHHHHHHHHH",
"HHHHHHHHHHHHHHHH",
"HHHHHHHHHHHHHHHH",
"HHHSSSHSSHSSSHHH",
"HHS..........SHH",
"HH............HH",
"HH............HH",
],
'chris': [  # brown hair + black headband
"................",
"................",
"....HHHHHHHH....",
"...HHHHHHHHHH...",
"..HHHHHHHHHHHH..",
"..BBBBBBBBBBBB..",
".HHSSSSSSSSSSHH.",
".H............H.",
],
'michelle': [  # long brown hair with bangs
"................",
"....HHHHHHHH....",
"...HHHHHHHHHH...",
"..HHHHHHHHHHHH..",
".HHHHHHHHHHHHHH.",
".HHHHHHHHHHHHHH.",
"HHHSHSHSHSHSHHHH",
"HHH..........HHH",
"HHH..........HHH",
"HH............HH",
"HH............HH",
"HH............HH",
"HH............HH",
"HHH..........HHH",
"HHHH........HHHH",
".HHH........HHH.",
],
'goalie': [  # cap with brim (hair colour = cap)
"................",
"................",
"....HHHHHHHH....",
"...HHHHHHHHHH...",
"..HHHHHHHHHHHH..",
"..HHHHHHHHHHHH..",
"BBBBBBBBBBBBBBBB",
".SS..........SS.",
],
'ref': [  # bald, side hair
"................",
"................",
"................",
"................",
"................",
"................",
"................",
"BBS..........SBB",
"BB............BB",
],
'hero': [  # black spiky, title hero
"..H...H..H...H..",
"..HH.HHHHHH.HH..",
"..HHHHHHHHHHHH..",
".HHHHHHHHHHHHHH.",
".HHHHHHHHHHHHHH.",
".HHHHHHHHHHHHHH.",
".HHSHHSSSSHHSHH.",
".HH..........HH.",
],
}
HAIR_BLACK = {'bryan', 'jaimie', 'ref', 'hero'}
BACK_DEPTH = {'mike': 11, 'bryan': 11, 'nate': 9, 'mark': 11, 'jaimie': 12, 'chris': 10,
              'michelle': 15, 'goalie': 10, 'ref': 0, 'hero': 11}

def _grid(rows):
    a = np.zeros((16, 16), np.int16) - 1   # -1 keep
    for y, r in enumerate(rows):
        for x, ch in enumerate(r.ljust(16, '.')):
            a[y, x] = {'.': -1, 'H': 3, 'S': 2, 'B': 1}[ch]
    return a

def _outline(fill):
    res = fill.copy()
    res[edge_mask(fill)] = 1
    return res

def make_head(style, view, wind=0):
    base = style if style in HAIR else 'mike'
    hair = _grid(HAIR[base])
    hc = 1 if base in HAIR_BLACK else 3
    if view == 'front':
        a = parse_art(FACE_FRONT)
        for y in range(16):
            for x in range(16):
                v = hair[y, x]
                if v == 3: a[y, x] = hc
                elif v == 2: a[y, x] = 2
                elif v == 1: a[y, x] = 1
        res = _outline(a)
        # eyebrows + tall eyes + mouth (only on skin)
        feats = [(7, 3), (7, 4), (7, 11), (7, 12), (6, 4), (6, 11),
                 (8, 5), (9, 5), (10, 5), (8, 10), (9, 10), (10, 10), (12, 7), (12, 8)]
        if base == 'michelle':
            feats = [(8, 5), (9, 5), (10, 5), (8, 10), (9, 10), (10, 10), (7, 4), (7, 11), (12, 7), (12, 8)]
        if base == 'ref':
            feats += [(12, 5), (12, 6), (12, 9), (12, 10), (11, 6), (11, 9)]   # moustache
        for (y, x) in feats:
            if a[y, x] == 2: res[y, x] = 1
        if base == 'michelle':      # eyelashes
            for (y, x) in ((8, 4), (8, 11)):
                if a[y, x] == 2: res[y, x] = 1
    elif view == 'side':
        a = parse_art(FACE_SIDE)
        for y in range(16):
            for x in range(16):
                v = hair[y, 8 + x // 2]
                if v == 3: a[y, x] = hc
                elif v == 1: a[y, x] = 1
        d = BACK_DEPTH[base]
        for y in range(16):
            for x in range(9, 16):
                if a[y, x] and y <= d and not (base != 'michelle' and 8 <= y <= 10 and x <= 11):
                    a[y, x] = hc
        if base == 'goalie':
            for x in range(0, 9): a[6, x] = 1      # brim sticks forward
        res = _outline(a)
        for (y, x) in ((6, 2), (6, 3), (6, 4), (8, 3), (9, 3), (10, 3), (12, 1), (12, 2)):
            if a[y, x] == 2: res[y, x] = 1
        if a[9, 10] == 2:   # ear
            res[8, 10] = 1; res[9, 11] = 1; res[10, 10] = 1
        if base == 'ref': res[12, 3] = 1; res[11, 4] = 1
    else:  # back
        a = parse_art(FACE_FRONT)
        for y in range(16):
            for x in range(16):
                v = hair[y, x]
                if v in (3, 1): a[y, x] = hc if v == 3 else 1
        d = BACK_DEPTH[base]
        for y in range(16):
            for x in range(16):
                if a[y, x] and y <= d: a[y, x] = hc if (base != 'chris' or y != 5) else 1
        if base == 'chris':
            for x in range(16):
                if a[5, x]: a[5, x] = 1
        res = _outline(a)
    if wind:
        for y in range(1, 7):
            ln = 2 + ((y + wind) % 3)
            for x in range(16 - ln, 16):
                if res[y, x] == 0: res[y, x] = 1
    return res

BODY = {
'stand': ["...KKJJJJJJKK...","..KJJJJJJJJJJK..",".KSKJJJJJJJJKSK.",".KSKJJJJJJJJKSK.",
          "..KKKKKKKKKKKK..","....KSSKKSSK....","....KSSKKSSK....","...KKKKK.KKKKK.."],
'run1':  ["...KKJJJJJJKK...","..KJJJJJJJJJJK..",".KSKJJJJJJJJKKK.",".KKKJJJJJJJJKSK.",
          "..KKKKKKKKKKKK..","...KSSSK..KSSK..","..KKKKK...KSSK..","..........KKKK.."],
'run2':  ["...KKJJJJJJKK...","..KJJJJJJJJJJK..",".KKKJJJJJJJJKSK.",".KSKJJJJJJJJKKK.",
          "..KKKKKKKKKKKK..","..KSSK..KSSSK...","..KSSK...KKKKK..","..KKKK.........."],
'sstand':[".....KKJJJJK....","....KJJJJJJJK...","....KJJSSJJJK...","....KJJSSJJJK...",
          "....KKKKKKKKK...",".....KSSKSSK....",".....KSSKSSK....","....KKKKKKKK...."],
'srun1': [".....KKJJJJK....","....KJJJJJJJK...","..KSSJJJJJJJK...","..KKKKJJJJJJK...",
          "....KKKKKKKKK...","...KSSK..KSSK...","..KSSK....KSSK..","..KKKK....KKKK.."],
'srun2': [".....KKJJJJK....","....KJJJJJJJK...","....KJJJJJJSSK..","....KJJJJJJKKK..",
          "....KKKKKKKKK...",".....KSSSSSK....","....KSSKKSSK....","....KKKK.KKKK..."],
'kick':  [".....KKJJJJK....","....KJJJJJJJK...","....KJJJJJJJSSK.","....KJJJJJJJKKK.",
          "..KKKKKKKKKKK...","KKSSSSSKKSSK....","KKKKKKK..KSSK...",".........KKKK..."],
'slide': ["................","................","........KKJJJJK.",".......KJJJJJJJK",
          "..KKKKKKKJJJJJJK","KKSSSSSSKKKKKKK.","KKKKKKKKKSSSK...",".........KKK...."],
'fall':  ["................","................","................","..KK......KKKK..",
          ".KSSKKKKKKJJJJK.","..KSSKJJJJJJJJK.","...KKKJJJJJJJK..",".....KKKKKKKK..."],
'sit':   [".....KKJJJJK....","....KJJJJJJJK...","....KJJSSJJJK...","....KJJJJJJJK...",
          "...KKKKKKKKKK...","..KSSSSSSKKK....","..KSSKKKK.......","..KKK..........."],
'celeb': ["KSK.KJJJJJJK.KSK","KSKKJJJJJJJJKKSK",".KKJJJJJJJJJJKK.","...KJJJJJJJJK...",
          "...KKKKKKKKKK...","....KSSKKSSK....","....KSSKKSSK....","...KKKKK.KKKKK.."],
'dive':  ["................","................","................","KK..KKKKKKK.....",
          "SSKKJJJJJJJKKKK.","KKKJJJJJJJJKSSSK","...KKKKKKKKKKKKK","................"],
}
BODY_HEAD = {'stand':(0,0),'run1':(0,1),'run2':(0,1),'sstand':(0,0),'srun1':(0,1),'srun2':(0,1),
             'kick':(1,0),'slide':(4,9),'fall':(6,12),'sit':(0,2),'celeb':(0,0),'dive':(-9,10)}
