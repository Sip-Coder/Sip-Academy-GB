"""Steep and Energy demonstration loops. All dimensions are native pixels."""
from math import pi, cos, sin
from PIL import Image, ImageDraw


def draw(stop, academy, frame):
    art = Image.new('L', (112, 40))
    d = ImageDraw.Draw(art)
    f = frame % 4
    accent = dict(tea="d98337", kombucha="ec9d30", protein="edb539",
                  energy="e45045", coffee="cb7437", health="ffac29")[academy]
    if stop == "leaf-cherry":
        accent = "ed5140"
    palette = ["fff4d2", "18273b", "258473", accent]
    sway = (0, 1, 0, -1)[f]

    def line(*p, c=1, w=1):
        d.line(p, c, w)

    def rect(x, y, a, b, c=0, radius=1):
        d.rounded_rectangle((x, y, a, b), radius, c, 1)

    def oval(x, y, rx, ry, c=3):
        d.ellipse((x-rx, y-ry, x+rx, y+ry), c, 1)

    def poly(*p, c=2):
        d.polygon(p, c, 1)

    def pipe(*p):
        line(*p, w=5)
        line(*p, c=2, w=3)
        line(*p, c=0)

    def pip(x, y, c=3):
        oval(x, y, 3, 3, c)
        line(x-1, y-1, x, y-1, c=0)

    def leaf(x, y, s=1):
        poly(x, y, x+3*s, y-6, x+10*s, y-7, x+8*s, y-2, x+5*s, y)
        line(x+2*s, y-1, x+6*s, y-4, c=0)

    def burst(x, y):
        for dx, dy in ((0, -5), (4, -2), (4, 2), (0, 5), (-4, 2), (-4, -2)):
            line(x, y, x+dx, y+dy, c=2)

    def flow(x, y=18):
        for i in range(2):
            a = x+i*5
            line(a-2, y-3, a+1, y, a-2, y+3, c=2 if f%2 == i else 1, w=2)

    def hopper(x):
        poly(x-12, 4, x+12, 4, x+4, 14, x+4, 17, x-4, 17, x-4, 14)
        rect(x-13, 3, x+13, 6, 0)
        line(x-6, 7, x-2, 12, c=0)
        line(x+6, 7, x+2, 12)

    def wheel(x, y, r):
        oval(x, y, r, r, 2)
        oval(x, y, r-2, r-2, 0)
        for i in range(3):
            a = (i+f/4)*2*pi/3
            line(x, y, x+round((r-3)*cos(a)), y+round((r-3)*sin(a)), c=1, w=2)
        oval(x, y, 2, 2)

    def bath(x, n, top=16):
        rect(x, top, x+n, 35, 0, 3)
        d.rectangle((x+2, top+5, x+n-2, 33), 2)
        for j in range(4):
            a = x+3+((j*7+f*2) % (n-8))
            line(a, top+4, a+3, top+4, c=2)
            line(a, 32-(f+3*j) % (29-top), a+1, 32-(f+3*j) % (29-top), c=0)
        rect(x-1, top-1, x+n+1, top+1, 0)

    def belt(a, b):
        rect(a, 28, b, 34, 2, 3)
        for x in range(a+4, b-2, 9):
            oval(x, 31, 2, 2, 0)
            d.point((x+sway, 31), 1)
        for x in (a+5, b-7):
            line(x, 35, x, 36, w=2)

    def vat(x, stir=False):
        rect(x-12, 8, x+12, 34, 0, 5)
        rect(x-14, 8, x+14, 11, 2)
        rect(x-11, 31, x+11, 34, 2)
        d.rectangle((x-10, 18, x+10, 30), 3)
        line(x-8, 15, x-8, 27, c=0, w=2)
        line(x+9, 13, x+9, 28, c=2)
        for j in range(6):
            a, b = x-6+(j*5 % 14), 29-(3*f+5*j) % 12
            line(a, b, a+1, b, c=0)
        if stir:
            rect(x-4, 2, x+4, 7, 2)
            line(x, 7, x, 27, w=2)
            r = (7, 5, 1, 5)[f]
            line(x-r, 24-sway, x+r, 24+sway, w=3)
        else:
            rect(x-5, 5, x+5, 8, 3)

    def gauge(x):
        rect(x-9, 13, x+9, 35, 2, 3)
        oval(x, 21, 7, 7, 0)
        line(x, 21, x+2+sway, 17)
        oval(x, 21, 1, 1)
        line(x-5, 31, x+1, 31)
        d.point((x+5, 31), 0)

    def bag(x):
        poly(x-9, 13, x+9, 13, x+8, 18, x+10, 33, x+8, 35,
             x-9, 35, x-10, 33, x-8, 18, c=3)
        line(x-8, 16, x+8, 16)
        line(x+7, 22, x+7, 33, c=0)
        oval(x-1, 25, 5, 5, 0)
        if academy == 'coffee':
            oval(x-1, 25, 2, 3, 1)
            line(x, 23, x-2, 27, c=0)
        else:
            poly(x-4, 28, x-3, 24, x+2, 22, x+1, 26)

    def bottle(x, full=True):
        poly(x-2, 11, x+2, 11, x+2, 15, x+5, 18, x+5, 32, x-5, 32, x-5, 18, x-2, 15, c=0)
        fill = 17 if full else 28-3*f
        d.rectangle((x-4, fill, x+4, 31), 3)
        if full:
            rect(x-3, 10, x+3, 12, 2)
            rect(x-5, 20, x+5, 27, 2)
            line(x-1, 25, x+2, 22, c=0, w=2)
        line(x-3, 18, x-3, 30, c=0)

    line(3, 36, 108, 36)
    line(9, 38, 27, 38, c=2)
    line(38, 38, 76, 38, c=2)
    line(88, 38, 103, 38, c=2)

    if stop in ("leaf-cherry", "leaf-tips", "leaf-guarana"):
        line(5, 35, 17, 21, 24, 12, 33, 8, w=2)
        leaf(16, 20, -1)
        leaf(25, 14, 1)
        leaf(22, 12, -1)
        if stop == 'leaf-tips':
            leaf(14, 26)
            leaf(32, 9)
            leaf(37+3*f, 14+2*f, -1)
            poly(44, 22, 75, 22, 70, 35, 49, 35, c=3)
            for u in (49, 53, 57, 61, 65, 69):
                line(u, 23, u+(59-u)//4, 34)
            for v in (26, 30):
                line(48, v, 71, v)
            leaf(58, 21, -1)
            leaf(58, 21)
            leaf(65, 21)
            flow(80)
            leaf(96, 22, -1)
            leaf(96, 28)
            line(95, 31, 97, 15, w=2)
            oval(98, 12, 2, 4)
        elif stop == 'leaf-guarana':
            for u, v in ((23, 23), (32, 27), (36, 18)):
                oval(u, v, 6, 6)
                oval(u, v, 4, 3, 0)
                oval(u, v, 2, 2, 1)
                d.point((u-1, v), 0)
            flow(44)
            vat(66)
            rect(86, 9, 107, 35, 2)
            rect(88, 12, 105, 26, 0)
            line(89, 23, 92, 22, 94, 15+sway, 96, 23, 99, 20, 101, 23, 104, 23)
            line(90, 30, 95, 30)
        else:
            for u, v, color in ((20, 20, 2), (26, 18, 3), (32, 18, 3), (24, 25, 3)):
                pip(u, v, color)
            pip(38+2*f, 7+3*f)
            bath(41, 34)
            pip(56, 28)
            pip(65, 30)
            line(61+sway, 19, 65+sway, 19, w=2)
            flow(79)
            for u in (90, 97, 104):
                pip(u, 32)
                pip(u-2, 26)
            pip(97, 20)
    elif stop in ('leaf-pulp', 'leaf-hull', 'leaf-mill'):
        for u in (10, 17, 24):
            pip(u, 28)
            pip(u-3, 22)
        pip(13, 16)
        line(4, 32, 29, 32, w=2)
        flow(28, 12)
        hopper(51)
        rect(36, 16, 66, 34, 2)
        wheel(44, 24, 7)
        wheel(58, 24, 7)
        line(66, 22, 78, 25, w=2)
        if stop == 'leaf-pulp':
            bath(77, 30)
            for u in (82, 90, 99):
                line(u, 4, u, 6+f, c=2, w=2)
                oval(u, 28+sway, 3, 2, 0)
        elif stop == 'leaf-hull':
            for u in (81, 91, 100):
                oval(u, 15+sway, 4, 3, 2)
                line(u, 13+sway, u-1, 17+sway)
            for u in range(78, 108, 5):
                line(u, 22+sway, u+2, 22+sway, w=2)
            for u in (80, 87, 94, 101):
                oval(u, 31, 2, 2, 2)
        else:
            poly(80, 10, 101, 10, 101, 19, 93, 31, 89, 31, 80, 19)
            rect(79, 8, 102, 11)
            line(90, 7, 90, 3, 107, 3, 107, 12, w=3)
            for j in range(3):
                v = 14+j*4
                line(83+j*2, v+sway, 98-j*2, v-sway, c=0)
            d.point((91, 32+f), 1)
    elif stop == 'leaf-dry':
        oval(13, 10, 5, 5)
        for i in range(8):
            a = i*pi/4
            line(13+7*cos(a), 10+7*sin(a), 13+9*cos(a), 10+9*sin(a), c=3)
        for u in (10, 66):
            line(u, 26, u, 35, w=3)
        rect(4, 20, 73, 27, 2)
        for j in range(18):
            oval(7+7*(j%9)+2*(j//9), 16+4*(j//9), 3, 2)
        u = 42+9*sway
        line(u, 17, u+14+(f-1)*2, 2, w=3)
        rect(u-8, 16, u+9, 19)
        for i in range(5):
            line(u-7+i*4, 20, u-7+i*4, 22)
        gauge(96)
        line(87, 27, 81, 27, 79, 12, 71, 12, 68, 19)
    elif stop == 'leaf-roast':
        hopper(20)
        rect(6, 16, 31, 34, 2)
        pipe(30, 22, 43, 22)
        oval(51, 19, 16, 16)
        wheel(51, 19, 13)
        for j in range(6):
            pip(41+(j*4+f*2)%20, 29-((f+j)%4))
        line(65, 25, 77, 28, w=3)
        for u in (79, 89, 99):
            line(u, 16, u+sway, 11, u-1, 7, u+sway, 3, c=2)
        oval(90, 25, 16, 6, 2)
        for j in range(7):
            oval(78+4*j, 23+(j%2)*3, 2, 2)
        rect(74, 28, 106, 34, 2)
        line(90, 23, 90+11*sway, 18, w=2)
    elif stop in ('leaf-bag', 'leaf-tea-pack'):
        hopper(17)
        for j in range(3):
            oval(12+(2*j+f)%9, 18+3*j, 1, 1)
        rect(5, 27, 29, 34, 2)
        line(10, 31, 22, 31, c=0)
        flow(33)
        if stop == 'leaf-bag':
            bag(56)
            rect(43, 6+2*f, 69, 11+2*f, 2)
            for i in range(47, 69, 4):
                line(i, 8+2*f, i, 10+2*f)
        else:
            for u in (47, 55, 63):
                line(u, 15, u+sway, 10, u-1, 7, u+sway, 3, c=3)
                leaf(u, 23, -1)
            for u in range(41, 72, 5):
                line(u, 25, u+2, 25, w=2)
            for u in (46, 51, 59, 67):
                d.point((u+sway, 29+f), 1)
        flow(74)
        if academy == 'kombucha':
            rect(86, 16, 106, 35, 2)
            rect(84, 12, 108, 16, 3)
            rect(92, 9, 99, 12, 3)
            leaf(92, 30)
        else:
            bag(96)
    elif stop == 'leaf-roll':
        rect(4, 23, 34, 30, 2)
        for u in (14, 22, 31):
            leaf(u, 22, -1)
            line(u-6, 12, u-4+sway, 9, u-6, 6-f, c=2)
        flow(37)
        rect(46, 23, 74, 34, 2)
        rect(49+sway*3, 9, 70+sway*3, 23, 3)
        rect(53+sway*3, 5, 66+sway*3, 9)
        for u in range(52, 70, 4):
            line(u+sway*3, 12, u+sway*3, 20)
        flow(78)
        for i in range(3):
            v = 13+i*9
            rect(86, v, 108, v+3, 2)
            for u in range(89, 107, 5):
                oval(u, v-2, 2, 2)
    elif stop in ('leaf-steep', 'leaf-culture', 'leaf-dose', 'leaf-blend'):
        pipe(24, 15, 51, 15)
        pipe(58, 24, 87, 24)
        if stop in ('leaf-steep', 'leaf-dose'):
            rect(4, 28, 31, 34, 2)
            poly(6, 19, 29, 19, 23, 27, 12, 27, c=3)
            if stop == 'leaf-steep':
                leaf(14, 18)
                leaf(16, 18, -1)
            else:
                rect(12, 3, 21, 7, 2)
                line(17, 7, 17, 10)
                oval(17, 12+f, 1, 2)
        elif stop == 'leaf-blend' and academy == 'protein':
            hopper(17)
            for j in range(11):
                d.point((13+(j*3)%10, 18+(j+f*2)%10), 1)
            rect(7, 28, 28, 33, 2)
        else:
            vat(18)
        if stop == 'leaf-dose':
            wheel(54, 20, 13)
        else:
            vat(54, stop in ('leaf-steep', 'leaf-blend'))
        if stop == 'leaf-culture' or (stop == 'leaf-blend' and academy == 'health'):
            gauge(95)
        else:
            vat(94, stop != 'leaf-steep')
            if stop == 'leaf-steep':
                burst(77, 9)
        for u in (30, 70):
            line(u+f*2, 13, u+f*2, 17, w=2)
    elif stop == 'leaf-citrus':
        for u in (10, 22, 34):
            oval(u, 18, 6, 6)
            leaf(u, 13)
        rect(3, 24, 42, 34, 2)
        flow(46)
        bath(57, 50)
        pipe(61, 9, 61, 4, 101, 4, 101, 9)
        for u in range(64, 101, 7):
            line(u, 8+f, u, 10+f, c=2)
        for u in (67, 79, 91):
            poly(u-4, 26, u-2, 23, u, 25, u+3, 23, u+5, 26, u, 31, c=3)
    elif stop == 'leaf-press':
        rect(4, 23, 36, 34, 2)
        poly(8, 23, 20, 9, 32, 23, c=3)
        d.pieslice((6, 3+2*f, 34, 29+2*f), 180, 360, 3, 1)
        line(6, 15+2*f, 34, 15+2*f, c=0)
        line(20, 7+2*f, 20, 15+2*f)
        pipe(73, 24, 96, 24)
        vat(65, True)
        rect(93, 8, 103, 34, 2)
        for j in range(11, 31, 4):
            line(95, j, 101, j, c=0)
    elif stop == 'leaf-peas':
        for u in (6, 13, 21):
            line(u, 34, u+sway, 17)
            leaf(u, 20)
        rect(35, 9, 62, 29, 3)
        rect(39, 2, 53, 14, 2)
        line(41, 11, 48, 4, c=0)
        poly(23, 25, 38, 17, 41, 30, 25, 30)
        wheel(30, 24, 8)
        wheel(46, 29, 6)
        wheel(60, 30, 5)
        line(60, 13, 74, 6, 86, 6, 86, 11, w=3)
        for j in range(3):
            oval(86+3*j, 14+f+j*3, 2, 2)
        rect(76, 25, 106, 35, 2)
        for u in range(79, 105, 5):
            oval(u, 28, 2, 2)
    elif stop == 'leaf-heat':
        pipe(4, 14, 43, 14, 43, 8, 73, 8, 73, 16, 44, 16, 44, 24, 107, 24)
        for u in (10, 83):
            for j in range(4):
                x = u+j*5
                rect(x, 8, x+5, 30, 3 if u == 10 else 2)
                line(x+2, 10, x+2, 21, c=0)
        for u in (8, 16, 25):
            poly(u, 35, u+2, 30-sway, u+5, 35, c=3)
        burst(76, 30)
        for x, v in ((47+5*f, 8), (68-5*f, 16), (47+5*f, 24)):
            line(x, v-1, x, v+1, w=2)
    elif stop in ('leaf-fill', 'leaf-cold'):
        belt(4, 107)
        for u in (17, 43, 70, 96):
            bottle(u, u != 17)
        rect(4, 2, 51, 6, 2)
        line(17, 6, 17, 10, w=3)
        line(17, 10, 17, 28-f*3, c=3)
        rect(37, 4+sway, 49, 9+sway, 2)
        if stop == 'leaf-cold':
            burst(83, 12)
            burst(104, 6)
        else:
            wheel(82, 17, 6)
            line(76, 17, 76, 26, w=2)
    elif stop == 'leaf-case':
        belt(4, 106)
        for x in (10, 23, 36, 56, 69):
            bottle(x)
        rect(49, 19+f, 76, 32, 3)
        line(49, 19+f, 44, 14+f, w=2)
        line(76, 19+f, 81, 14+f, w=2)
        rect(83, 13, 107, 32, 3)
        rect(92, 13, 97, 20, 0)
        for u in (86, 88, 91, 93, 96, 98):
            line(u, 24, u, 29)
        if academy != 'energy':
            burst(80, 6)
    else:
        raise ValueError(stop)
    return art, palette
