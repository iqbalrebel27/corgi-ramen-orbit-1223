#!/usr/bin/env python3
"""Corgi astronaut slurping ramen in zero gravity — original procedural art, stdlib only."""
import math, os, struct, zlib

W = H = 1024
SS = 2
CW, CH = W * SS, H * SS
buf = bytearray(CW * CH * 3)

def C(hexs):
    return tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4))

def put(x, y, col, a=1.0):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        if a >= 1.0:
            buf[i], buf[i+1], buf[i+2] = col
        else:
            buf[i]   = int(buf[i]   * (1-a) + col[0] * a)
            buf[i+1] = int(buf[i+1] * (1-a) + col[1] * a)
            buf[i+2] = int(buf[i+2] * (1-a) + col[2] * a)

def ellipse(cx, cy, rx, ry, col, a=1.0, rot=0.0, clip=None):
    cx, cy, rx, ry = cx*SS, cy*SS, rx*SS, ry*SS
    R = max(rx, ry) + 2
    cs, sn = math.cos(rot), math.sin(rot)
    for y in range(int(cy-R), int(cy+R)+1):
        for x in range(int(cx-R), int(cx+R)+1):
            dx, dy = x-cx, y-cy
            u = (dx*cs + dy*sn) / rx
            v = (-dx*sn + dy*cs) / ry
            if u*u + v*v <= 1.0:
                if clip and not clip(x/SS, y/SS):
                    continue
                put(x, y, col, a)

def circle(cx, cy, r, col, a=1.0, clip=None):
    ellipse(cx, cy, r, r, col, a, 0.0, clip)

def ring(cx, cy, r, wdt, col, a=1.0, a0=0.0, a1=math.tau):
    steps = max(24, int(r * SS * 2))
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * i / steps
        circle(cx + r*math.cos(t), cy + r*math.sin(t), wdt/2, col, a)

def poly(pts, col, a=1.0, clip=None):
    P = [(x*SS, y*SS) for x, y in pts]
    ys = [p[1] for p in P]
    for y in range(int(min(ys)), int(max(ys))+1):
        nodes = []
        for i in range(len(P)):
            x1, y1 = P[i]; x2, y2 = P[(i+1) % len(P)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            for x in range(int(nodes[i]), int(nodes[i+1])+1):
                if clip and not clip(x/SS, y/SS):
                    continue
                put(x, y, col, a)

def line(x1, y1, x2, y2, wdt, col, a=1.0):
    d = max(1, int(math.hypot(x2-x1, y2-y1) * SS))
    for i in range(d + 1):
        t = i / d
        circle(x1 + (x2-x1)*t, y1 + (y2-y1)*t, wdt/2, col, a)

def curve(pts, wdt, col, a=1.0):
    # Catmull-Rom through pts
    P = [pts[0]] + list(pts) + [pts[-1]]
    prev = None
    for i in range(len(P) - 3):
        p0, p1, p2, p3 = P[i], P[i+1], P[i+2], P[i+3]
        for j in range(41):
            t = j / 40; t2, t3 = t*t, t*t*t
            x = 0.5*((2*p1[0]) + (-p0[0]+p2[0])*t + (2*p0[0]-5*p1[0]+4*p2[0]-p3[0])*t2 + (-p0[0]+3*p1[0]-3*p2[0]+p3[0])*t3)
            y = 0.5*((2*p1[1]) + (-p0[1]+p2[1])*t + (2*p0[1]-5*p1[1]+4*p2[1]-p3[1])*t2 + (-p0[1]+3*p1[1]-3*p2[1]+p3[1])*t3)
            if prev:
                line(prev[0], prev[1], x, y, wdt, col, a)
            prev = (x, y)

def rrect(x, y, w, h, r, col, a=1.0):
    ellipse(x+r, y+r, r, r, col, a); ellipse(x+w-r, y+r, r, r, col, a)
    ellipse(x+r, y+h-r, r, r, col, a); ellipse(x+w-r, y+h-r, r, r, col, a)
    poly([(x+r, y), (x+w-r, y), (x+w-r, y+h), (x+r, y+h)], col, a)
    poly([(x, y+r), (x+w, y+r), (x+w, y+h-r), (x, y+h-r)], col, a)

FONT = {
 'A':"01110 10001 10001 11111 10001 10001 10001",'B':"11110 10001 10001 11110 10001 10001 11110",
 'E':"11111 10000 10000 11110 10000 10000 11111",'G':"01110 10001 10000 10111 10001 10001 01111",
 'M':"10001 11011 10101 10101 10001 10001 10001",'N':"10001 11001 10101 10011 10001 10001 10001",
 'O':"01110 10001 10001 10001 10001 10001 01110",'R':"11110 10001 10001 11110 10100 10010 10001",
 'Z':"11111 00001 00010 00100 01000 10000 11111",'-':"00000 00000 00000 01110 00000 00000 00000",
 'S':"01111 10000 10000 01110 00001 00001 11110",'L':"10000 10000 10000 10000 10000 10000 11111",
 'C':"01110 10001 10000 10000 10000 10001 01110",'I':"01110 00100 00100 00100 00100 00100 01110",
 'U':"10001 10001 10001 10001 10001 10001 01110",'P':"11110 10001 10001 11110 10000 10000 10000",
 '!':"00100 00100 00100 00100 00100 00000 00100",'0':"01110 10001 10011 10101 11001 10001 01110",
 ' ':"00000 00000 00000 00000 00000 00000 00000"}
def text(x, y, s, scale, col):
    cx = x
    for ch in s:
        rows = FONT.get(ch, FONT[' ']).split()
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == '1':
                    rrect(cx + rx*scale, y + ry*scale, scale, scale, scale*0.3, col)
        cx += 6 * scale
    return cx - x

# ---------- background: capsule interior ----------
top, bot = C("0d2f4a"), C("1b5578")
for y in range(CH):
    t = y / CH
    col = tuple(int(top[i]*(1-t) + bot[i]*t) for i in range(3))
    row = bytes(col) * CW
    buf[y*CW*3:(y+1)*CW*3] = row
# wall panels
for (x, y, w, h) in [(24, 700, 210, 300), (800, 760, 200, 240), (24, 60, 170, 150)]:
    rrect(x, y, w, h, 22, C("1d4a68"), 0.75)
for (x, y) in [(48, 724), (210, 724), (48, 976), (210, 976), (824, 784), (976, 784)]:
    circle(x, y, 7, C("7fb3cc")); circle(x-2, y-2, 2.5, C("dff3ff"))
# little control lights
for i, col in enumerate(["ffcf5c", "7ee08a", "ff8a7a"]):
    circle(60 + i*38, 120, 11, C(col)); circle(56 + i*38, 116, 3.5, C("ffffff"))
rrect(48, 148, 122, 34, 8, C("0d2f47"))
curve([(56, 172), (80, 156), (104, 170), (128, 154), (162, 166)], 4, C("7ee0d2"))

# ---------- round window with Earth ----------
WX, WY, WR = 735, 295, 252
circle(WX, WY, WR+26, C("5b7d94"))
circle(WX, WY, WR+14, C("9fc3d9"))
circle(WX, WY, WR, C("06182e"))
def in_window(x, y):
    return (x-WX)**2 + (y-WY)**2 <= WR*WR
import random
random.seed(27)
for _ in range(90):
    ang, rr = random.uniform(0, math.tau), WR * math.sqrt(random.uniform(0, 1)) * 0.97
    sx, sy = WX + rr*math.cos(ang), WY + rr*math.sin(ang)
    circle(sx, sy, random.uniform(1.2, 3.2), C("ffffff"), random.uniform(0.5, 1.0))
EX, EY, ER = 775, 345, 185
def in_earth(x, y):
    return in_window(x, y) and (x-EX)**2 + (y-EY)**2 <= ER*ER
circle(EX, EY, ER, C("2e7fd9"), clip=in_window)
ellipse(EX-70, EY+95, 150, 80, C("1d5fb8"), 0.55, 0.4, clip=in_earth)   # ocean shade
# irregular continents (layered offset blobs, tan coast under green) — not broccoli
for (x, y, rx, ry, rot) in [(700, 255, 62, 36, -0.4), (740, 310, 40, 54, 0.3),
                            (850, 245, 50, 28, 0.2), (665, 385, 36, 22, 0.5), (860, 410, 44, 26, -0.3),
                            (775, 460, 58, 24, 0.15)]:
    ellipse(x, y, rx, ry, C("3d9e5f"), 1.0, rot, clip=in_earth)
    ellipse(x+rx*0.55, y+ry*0.45, rx*0.62, ry*0.7, C("3d9e5f"), 1.0, rot+0.6, clip=in_earth)
    ellipse(x-rx*0.55, y-ry*0.4, rx*0.55, ry*0.62, C("46a866"), 1.0, rot-0.5, clip=in_earth)
    ellipse(x-rx*0.45, y+ry*0.35, rx*0.5, ry*0.55, C("3d9e5f"), 1.0, rot+0.5, clip=in_earth)
    ellipse(x+rx*0.5, y-ry*0.3, rx*0.42, ry*0.5, C("57b877"), 0.95, rot-0.4, clip=in_earth)
    ellipse(x-rx*0.2, y-ry*0.25, rx*0.4, ry*0.45, C("2f8a4e"), 0.9, rot+0.2, clip=in_earth)
for (x, y, rx) in [(690, 320, 44), (820, 300, 50), (735, 430, 54), (880, 355, 38), (655, 230, 34)]:
    for (dx, dy, r) in [(-rx*0.55, 3, rx*0.4), (0, -5, rx*0.52), (rx*0.55, 4, rx*0.38)]:
        ellipse(x+dx, y+dy, r, r*0.36, C("ffffff"), 0.82, -0.08, clip=in_earth)
ring(EX, EY, ER-3, 9, C("8fd8ff"), 0.75)
ellipse(WX-95, WY-120, 110, 42, C("ffffff"), 0.20, -0.6, clip=in_window)  # glass sheen
for i in range(10):
    t = i / 10 * math.tau
    circle(WX + (WR+20)*math.cos(t), WY + (WR+20)*math.sin(t), 8, C("dff3ff"))
    circle(WX + (WR+20)*math.cos(t), WY + (WR+20)*math.sin(t), 4, C("5b7d94"))

# ---------- floating extras (behind corgi) ----------
def droplet(x, y, r, col="ffb84d"):
    circle(x, y, r, C(col)); poly([(x-r*0.7, y-r*0.4), (x+r*0.7, y-r*0.4), (x, y-r*1.9)], C(col))
    circle(x-r*0.35, y-r*0.3, r*0.28, C("fff3d6"))
droplet(905, 640, 15); droplet(120, 560, 12)
# zero-g broth spheres (round, glossy — gravity is off)
for (x, y, r) in [(955, 480, 17), (845, 565, 13), (96, 660, 14), (958, 955, 12), (70, 350, 11)]:
    circle(x, y, r, C("ffb84d")); circle(x-r*0.35, y-r*0.4, r*0.32, C("fff3d6"))
# escaping noodle: one thick open wavy strand fleeing right, narutomaki riding it
curve([(845, 540), (895, 478), (950, 492), (962, 552), (930, 606), (884, 600)], 17, C("e8a91c"))
curve([(845, 540), (895, 478), (950, 492), (962, 552), (930, 606), (884, 600)], 11, C("ffd94d"))
curve([(845, 540), (895, 478), (950, 492), (962, 552), (930, 606), (884, 600)], 4, C("fff6c8"))
circle(950, 490, 24, C("ffffff")); ring(950, 490, 13, 7, C("ff7fa5")); circle(950, 490, 5, C("ff7fa5"))
# narutomaki + egg floating
circle(150, 430, 30, C("ffffff")); ring(150, 430, 17, 8, C("ff7fa5")); circle(150, 430, 6, C("ff7fa5"))
ellipse(925, 745, 42, 32, C("ffffff"), 1.0, 0.4); circle(918, 740, 17, C("ffb02e")); circle(912, 734, 5, C("ffd98a"))

# ---------- corgi astronaut ----------
# backpack
rrect(105, 545, 120, 235, 42, C("e8641e"))
rrect(128, 575, 74, 90, 18, C("ffb02e"))
circle(165, 720, 20, C("ffffff")); text(146, 706, "O2", 4, C("e8641e")) if '2' in FONT else None
# tail puff
circle(185, 845, 46, C("ffffff")); circle(160, 820, 30, C("ffe9d2"))
# legs (short, floating, kicked)
ellipse(300, 885, 78, 52, C("f4f7fa"), 1.0, 0.5)
ellipse(520, 880, 78, 52, C("f4f7fa"), 1.0, -0.45)
ellipse(252, 918, 46, 34, C("e8641e"), 1.0, 0.5)    # boot
ellipse(568, 912, 46, 34, C("e8641e"), 1.0, -0.45)
# torso suit
ellipse(405, 690, 205, 195, C("f4f7fa"))
ellipse(405, 730, 150, 140, C("ffffff"))
ellipse(405, 690, 205, 195, C("d7e4ee"), 0.0)
curve([(225, 640), (405, 700), (585, 640)], 10, C("d7e4ee"))
rrect(330, 665, 150, 92, 20, C("e8f1f8"))           # chest pack
for i, col in enumerate(["ff5a4d", "ffd94d", "4cb96a"]):
    circle(362 + i*42, 695, 13, C(col)); circle(358 + i*42, 691, 4, C("ffffff"))
rrect(348, 722, 114, 22, 9, C("16405c")); text(362, 727, "CORGI", 2.1, C("7ee0d2"))
# orange suit stripes
curve([(245, 800), (405, 855), (565, 800)], 20, C("ff8a3d"))
# suit shading + seams (body is not a white blob)
ellipse(520, 740, 95, 130, C("d7e4ee"), 0.55, -0.3)
curve([(255, 730), (300, 820), (380, 862)], 7, C("b9cfdf"))
curve([(555, 730), (515, 820), (440, 862)], 7, C("b9cfdf"))
# air hose backpack -> chest pack
curve([(205, 600), (255, 640), (320, 672)], 26, C("9fc3d9"))
curve([(205, 600), (255, 640), (320, 672)], 26, C("9fc3d9"))
for t in (0.2, 0.45, 0.7):
    circle(205 + 115*t, 600 + 72*t*t + 18*t, 15, C("5b7d94"), 0.5)
# mission patch: paw print on chest
circle(542, 768, 34, C("16405c")); ring(542, 768, 34, 5, C("ffd94d"))
ellipse(542, 778, 15, 12, C("ffffff"))
for dx, dy in [(-19, -12), (-7, -20), (7, -20), (19, -12)]:
    ellipse(542+dx, 768+dy, 7, 9, C("ffffff"))
# left arm waving
curve([(245, 640), (165, 560), (140, 470)], 74, C("f4f7fa"))
curve([(245, 640), (165, 560), (140, 470)], 74, C("f4f7fa"))
circle(138, 452, 44, C("ffffff"))                    # paw glove
for dx in (-26, 0, 26):
    circle(138+dx, 416, 17, C("ffffff"))
circle(138, 452, 15, C("ffb3c2"))                    # paw pad
# right arm reaching to chopsticks
curve([(565, 655), (640, 640), (668, 605)], 72, C("f4f7fa"))
circle(672, 600, 42, C("ffffff"))
for dx in (-20, 4, 26):
    circle(672+dx, 566, 15, C("ffffff"))

# head — CORGI: huge rounded upright ears, wide cheeks, protruding snout
HX, HY = 400, 425
OUT = C("5a3312")
# dark outline silhouettes first (thumbnail pop)
poly([(258, 368), (228, 188), (372, 228)], OUT)
poly([(542, 368), (574, 188), (430, 228)], OUT)
ellipse(HX, HY, 205, 182, OUT)
# ears (big, rounded tips)
poly([(272, 355), (246, 205), (362, 240)], C("e8862e"))
poly([(528, 355), (556, 205), (440, 240)], C("e8862e"))
circle(252, 212, 20, C("e8862e")); circle(550, 212, 20, C("e8862e"))
poly([(284, 322), (266, 232), (336, 256)], C("ffb3c2"))
poly([(518, 322), (538, 232), (468, 256)], C("ffb3c2"))
ellipse(HX, HY, 195, 172, C("f59a3c"))
ellipse(HX-150, HY+70, 62, 72, C("f59a3c"))          # fluffy cheek ruffs
ellipse(HX+150, HY+70, 62, 72, C("f59a3c"))
ellipse(HX, HY+58, 150, 118, C("ffffff"))            # white muzzle/cheeks
poly([(HX-42, HY-168), (HX+42, HY-168), (HX+26, HY-30), (HX-26, HY-30)], C("ffffff"))  # blaze
ellipse(HX-128, HY+62, 52, 40, C("ffffff"))
ellipse(HX+128, HY+62, 52, 40, C("ffffff"))
# protruding corgi snout toward the ramen (right), puffed cheeks mid-slurp
ellipse(HX+52, HY+72, 96, 62, C("ffffff"))
ellipse(HX+52, HY+72, 96, 62, C("f2e3d5"), 0.35)
ellipse(HX-118, HY+66, 46, 38, C("ffffff"))          # puffed left cheek
# blush
ellipse(HX-132, HY+42, 34, 20, C("ff9db0"), 0.9, -0.2)
ellipse(HX+140, HY+30, 30, 18, C("ff9db0"), 0.9, 0.2)
# brows raised in delight
curve([(HX-118, HY-78), (HX-82, HY-100), (HX-46, HY-82)], 12, C("8a4d16"))
curve([(HX+52, HY-88), (HX+84, HY-102), (HX+112, HY-90)], 10, C("8a4d16"))
# left eye big+sparkly; right eye squeezed shut in bliss (slurp face)
ellipse(HX-82, HY-18, 36, 44, C("2a1a12"))
circle(HX-70, HY-36, 13, C("ffffff")); circle(HX-94, HY+2, 6, C("ffffff"), 0.9)
curve([(HX+48, HY-8), (HX+82, HY-32), (HX+116, HY-8)], 13, C("2a1a12"))
# nose on snout tip + pursed O mouth actively sucking the noodle bundle
ellipse(HX+84, HY+30, 30, 23, C("2a1a12"))
ellipse(HX+74, HY+22, 10, 6, C("ffffff"), 0.85, -0.4)
curve([(HX+78, HY+52), (HX+74, HY+66), (HX+72, HY+76)], 6, C("d9b8a6"))  # philtrum nose->mouth
circle(HX+72, HY+92, 34, C("7a2e2e"))                # O mouth
circle(HX+72, HY+92, 34, C("7a2e2e"))
ring(HX+72, HY+92, 34, 9, C("c25e5e"))               # lips
ellipse(HX+72, HY+104, 20, 13, C("ff8fa8"))          # tongue tip inside O

# helmet glass over head
ring(HX, HY-2, 272, 13, C("bfeaff"), 0.95)
ellipse(HX-128, HY-150, 105, 40, C("ffffff"), 0.28, -0.65)
ellipse(HX+150, HY+128, 70, 26, C("ffffff"), 0.16, -0.65)
curve([(HX-210, HY+150), (HX, HY+225), (HX+210, HY+150)], 30, C("9fc3d9"))  # helmet collar
curve([(HX-210, HY+150), (HX, HY+225), (HX+210, HY+150)], 10, C("e8641e"))
# chest pack redrawn over glass bottom edge so buttons stay readable
rrect(330, 665, 150, 92, 20, C("e8f1f8"))
for i, col in enumerate(["ff5a4d", "ffd94d", "4cb96a"]):
    circle(362 + i*42, 695, 13, C(col)); circle(358 + i*42, 691, 4, C("ffffff"))
rrect(348, 722, 114, 22, 9, C("16405c")); text(362, 727, "CORGI", 2.1, C("7ee0d2"))

# ---------- ramen bowl + chopsticks + flying noodles ----------
BX, BY = 742, 712
# noodle bundle sucked straight into the O mouth (472,517): thick wavy ribbons
for k, (off, wdt, col) in enumerate([(0, 16, "ffd94d"), (30, 12, "ffcf3d"), (-28, 12, "ffe27a"), (14, 10, "ffd94d")]):
    pts = [(BX-40, BY-70), (660, 530+off), (600, 578+off), (540, 492+off//2), (478, 514+off//3)]
    curve(pts, wdt+5, C("e8a91c"))
    curve(pts, wdt, C(col))
    curve(pts, 4, C("fff6c8"))
# one noodle overshoots and loops over the helmet — slapstick
curve([(628, 512), (668, 462), (716, 478), (700, 528)], 13, C("e8a91c"))
curve([(628, 512), (668, 462), (716, 478), (700, 528)], 8, C("ffd94d"))
# loose noodle curl mid-air below
curve([(545, 640), (600, 692), (655, 645)], 12, C("e8a91c"))
curve([(545, 640), (600, 692), (655, 645)], 7, C("ffcf3d"))
# bowl (dark outline silhouette first)
poly([(BX-158, BY-64), (BX+158, BY-64), (BX+102, BY+100), (BX-102, BY+100)], C("5a1a12"))
ellipse(BX, BY-58, 158, 46, C("5a1a12"))
poly([(BX-148, BY-58), (BX+148, BY-58), (BX+96, BY+92), (BX-96, BY+92)], C("d93a2e"))
curve([(BX-120, BY-30), (BX-92, BY+40), (BX-70, BY+80)], 18, C("ff7a5c"), 0.55)  # bowl sheen
ellipse(BX, BY+92, 96, 26, C("b02a20"))
ellipse(BX, BY-58, 148, 40, C("ffffff"))
ellipse(BX, BY-58, 132, 33, C("ffb84d"))             # broth
for (x, y, rx) in [(BX-70, BY-66, 46), (BX+8, BY-52, 52), (BX+78, BY-68, 42)]:
    ellipse(x, y, rx, 15, C("ffd94d"))
    curve([(x-rx+8, y), (x-rx/2, y-11), (x, y), (x+rx/2, y-11), (x+rx-8, y)], 6, C("fff0a0"))
circle(BX-88, BY-72, 21, C("ffffff")); ring(BX-88, BY-72, 11, 6, C("ff7fa5"))   # narutomaki in bowl
ellipse(BX+92, BY-74, 30, 21, C("ffffff"), 1.0, 0.3); circle(BX+90, BY-76, 12, C("ffb02e"))
for (x, y) in [(BX-30, BY-80), (BX+40, BY-84), (BX+5, BY-40), (BX-105, BY-48)]:
    circle(x, y, 8, C("4cb96a")); circle(x, y, 3.5, C("d9f2c8"))              # green onion
# bowl band + label
curve([(BX-128, BY+18), (BX, BY+44), (BX+128, BY+18)], 16, C("ffffff"))
text(BX-64, BY+50, "RAMEN", 4.4, C("ffffff")); text(BX-63, BY+50, "RAMEN", 4.4, C("ffffff"))
# chopsticks from paw into bowl, gripping noodles
line(660, 582, BX+34, BY-90, 14, C("6e3a0e"))
line(686, 610, BX+72, BY-82, 14, C("8a4d16"))
curve([(BX+52, BY-86), (700, 585), (672, 600)], 12, C("ffd94d"))
circle(658, 592, 36, C("ffffff"))                    # paw gripping chopsticks, on top
for dx in (-22, 0, 22):
    circle(658+dx, 562, 14, C("ffffff"))
circle(658, 592, 13, C("ffb3c2"))
line(668, 578, BX+40, BY-88, 10, C("6e3a0e"))        # stick tips re-emerge from paw
# happy hearts floating by the slurp
def heart(x, y, r):
    circle(x-r*0.45, y-r*0.25, r*0.55, C("ff7fa5")); circle(x+r*0.45, y-r*0.25, r*0.55, C("ff7fa5"))
    poly([(x-r*0.95, y-r*0.05), (x+r*0.95, y-r*0.05), (x, y+r*1.05)], C("ff7fa5"))
heart(196, 318, 22); heart(150, 392, 15); heart(918, 640, 16)
# comic SLURP! burst — the joke reads at thumbnail size
import math as _m
burst = []
for i in range(24):
    ang = i / 24 * _m.tau
    rr = 92 if i % 2 == 0 else 66
    burst.append((392 + rr * 1.35 * _m.cos(ang), 92 + rr * 0.58 * _m.sin(ang)))
poly(burst, C("5a3312"))
burst2 = [(392 + (x-392)*0.93, 92 + (y-92)*0.86) for x, y in burst]
poly(burst2, C("ffd94d"))
text(318, 74, "SLURP!", 4.2, C("5a1a12"))
# steam / broth droplets near mouth
droplet(560, 452, 9); droplet(545, 585, 9)
for (x, y) in [(590, 440), (490, 595), (630, 600)]:
    circle(x, y, 7, C("4cb96a"))

# floating seasoning packet + spoon (zero-g clutter, bottom centre)
rrect(618, 862, 118, 84, 12, C("ff8a3d"))
rrect(618, 862, 118, 26, 12, C("d93a2e"))
text(634, 896, "ZERO-G", 2.6, C("ffffff"))
ellipse(800, 905, 34, 22, C("d7e4ee"), 1.0, 0.5)
line(824, 888, 884, 838, 13, C("9fc3d9"))
ellipse(796, 902, 22, 13, C("ffb84d"), 1.0, 0.5)

# foreground sparkle stars
def sparkle(x, y, r):
    poly([(x, y-r), (x+r*0.28, y-r*0.28), (x+r, y), (x+r*0.28, y+r*0.28),
          (x, y+r), (x-r*0.28, y+r*0.28), (x-r, y), (x-r*0.28, y-r*0.28)], C("fff3b0"))
sparkle(105, 300, 26); sparkle(950, 860, 30); sparkle(640, 150, 20); sparkle(90, 905, 22)

# ---------- downsample + PNG ----------
out = bytearray(W * H * 3)
for y in range(H):
    for x in range(W):
        acc = [0, 0, 0]
        for dy in range(SS):
            base = ((y*SS+dy) * CW + x*SS) * 3
            for dx in range(SS):
                i = base + dx*3
                acc[0] += buf[i]; acc[1] += buf[i+1]; acc[2] += buf[i+2]
        o = (y * W + x) * 3
        out[o], out[o+1], out[o+2] = acc[0]//4, acc[1]//4, acc[2]//4

def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)

raw = b"".join(b"\x00" + bytes(out[y*W*3:(y+1)*W*3]) for y in range(H))
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))
_outdir = os.environ.get("MAKEFUN_OUTPUT_DIR")
_cands = ([os.path.join(_outdir, "entry.png")] if _outdir else []) + \
         ["/output/entry.png", "output/entry.png", "./entry.png"]
for path in _cands:
    try:
        d = os.path.dirname(path)
        if d:
            os.makedirs(d, exist_ok=True)
        with open(path, "wb") as f:
            f.write(png)
        print("wrote", path, len(png), "bytes")
        break
    except OSError:
        continue
