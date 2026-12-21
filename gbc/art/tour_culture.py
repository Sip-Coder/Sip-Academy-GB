"""Animated Culture workshops and the two orders that leave the distributor."""
from PIL import Image, ImageDraw

INK, TEAL, GOLD = 1, 2, 3
SHOP = {'wine', 'spirits', 'beer', 'fermented'}
BASE = ['fff4d2', '192e40', '178677', 'efa13c']


def draw(stop, academy, frame):
    """Paint one frame directly at the native tile resolution."""
    im = Image.new('L', (112, 40))
    d = ImageDraw.Draw(im)
    r, l, o, p = d.rectangle, d.line, d.ellipse, d.polygon
    f = frame % 4
    swing = (0, 1, 0, -1)[f]
    palette = BASE.copy()
    if stop not in ('trade-dispatch', 'trade-receiving', 'trade-retail'):
        palette[3] = {'regional':'e54456', 'wine':'b53861', 'carbonated':'a5cd46',
                      'water':'69c9db', 'milk':'f0c27e', 'fermented':'fb8735',
                      'coffee':'ad5b31', 'tea':'dc7735'}.get(academy, palette[3])

    def shine(x, y):
        l((x-1,y,x+1,y),3)
        l((x,y-2,x,y+2),3)

    def fruit(x, y, size=5):
        o((x-size,y-size,x+size,y+size),3,1)
        l((x-size+2,y-1,x-size+3,y-2),0)
        l((x,y-size+1,x+1,y-size-2),1)
        p((x+1,y-size,x+3,y-size-3,x+6,y-size-3,x+4,y-size-1),2)

    def calyx(x,y):
        p((x-5,y-4,x-2,y-2,x,y-6,x+2,y-2,x+5,y-4,x+3,y+2,x,y+4,x-4,y+1),3,1)
        l((x-2,y-1,x,y+2),0)

    def crate(x, y, w=25):
        r((x,y,x+w,y+12),3,1)
        r((x+w-4,y+1,x+w-1,y+11),2)
        l((x,y+4,x+w,y+4),1)
        l((x,y+8,x+w,y+8),1)
        for u in (x+2,x+w-6):
            r((u,y,u+2,y+12),3,1)

    def belt(x,x2):
        r((x,29,x2,35),2,1)
        for i in range(x+4,x2-1,8):
            o((i-2,30,i+2,34),0,1)
            d.point((i+swing,32+(1,0,-1,0)[f]),1)

    def tank(x,y,w,h,level):
        r((x+2,y,x+w-2,y+h),0,1)
        r((x,y+2,x+w,y+h-2),0,1)
        r((x+1,y+2,x+w-1,y+h-2),0)
        r((x+1,y+level,x+w-1,y+h-3),3)
        r((x+w-4,y+2,x+w-1,y+h-2),2)
        l((x+3,y+5,x+3,y+h-5),0,2)
        for a in (y+3,y+h-4):
            r((x-1,a,x+w+1,a+2),2,1)
            l((x+2,a+1,x+6,a+1),0)

    def dial(x,y):
        o((x-7,y-7,x+7,y+7),2,1)
        o((x-5,y-5,x+5,y+5),0,1)
        l((x,y+2,x+f*2-3,y-3),1)
        l((x-1,y+1,x+1,y+1),1)

    def bottle(x,y):
        r((x-2,y-17,x+2,y-12),0,1)
        p((x-2,y-13,x-4,y-11,x-4,y,x+4,y,x+4,y-11,x+2,y-13),3,1)
        r((x-3,y-8,x+3,y-4),0)
        l((x-2,y-6,x+2,y-6),2)
        r((x-2,y-17,x+2,y-16),1)

    def glass(x,y,h,fill,stem=0):
        b = y-stem
        if stem:
            l((x,b,x,y),1,2)
            l((x-6,y,x+7,y),1)
        p((x-8,b-h,x-6,b-2,x-4,b,x+4,b,x+6,b-2,x+8,b-h),0,1)
        r((x-5,b-fill,x+5,b-2),3)
        l((x-4,b-h+3,x-4,b-4),0)
        l((x+5,b-h+3,x+5,b-4),2)

    def steam(x,y):
        for i in range(3):
            v=y-(f+2*i)%4
            a=x+7*i
            l((a,v,a+1,v-2,a-1,v-4,a,v-6),2)

    def bubbles(x,y,h):
        for i in range(7):
            a=x+i*7%15
            b=y-(i*5+f*2)%h
            o((a,b,a+2,b+2),0 if i%2 else 2)

    def spout(x,y,h,v):
        # flanged pipe with a bright moving marker
        l((x,y,h,y,h,v),1,5)
        l((x,y,h,y,h,v-1),2,3)
        a=x+2+(h-x-3)*f//4
        l((a,y,a+2,y),0)

    l((4,35,107,35),1)
    for x in (8,28,51,89):
        l((x,37,x+11,37),2)

    if stop in ('trade-lime','trade-apple'):
        for x,y in ((11,20),(22,20),(16,13)):
            fruit(x,y)
        crate(3,23)
        belt(32,107)
        for i in range(4):
            fruit(38+17*i+4*f,23)
        r((39,4,91,8),2,1)
        for a in (46,64,82):
            r((a-3,8,a+3,10),1)
            for j in (-1,0,1):
                y=12+(f+j)%4
                l((a+j*2,y,a+j*4,y+3),2)
        if stop=='trade-apple':
            palette[3]='ed5a3c'
    elif stop=='trade-ream':
        fruit(12,27,7)
        fruit(22,29)
        r((30,31,62,34),2,1)
        r((33,5,37,31),2,1)
        r((36,4,54,7),2,1)
        y=9+2*(swing+1)
        r((49,7,53,y+3),2,1)
        o((42,y,60,y+13),3,1)
        r((42,y+7,60,y+14),0)
        l((42,y+7,60,y+7),1)
        p((44,23,51,15,58,23),2,1)
        for x in (47,50,53):
            l((51,17,x,22),0)
        r((39,23,63,26),2,1)
        l((61,25,70,25),1,2)
        for j in range(3):
            d.point((70,26+(f+j*2)%5),3)
        r((64,30,77,34),3,1)
        l((63,29,78,29),1)
        for x in range(65,77,2):
            d.point((x,30),0)
        glass(95,34,22,8+f)
        shine(86,7)
    elif stop in ('trade-blend','trade-taste'):
        if stop=='trade-taste':
            for j in range(3):
                glass(11+j*18,34,16,6+j*3)
            x=11+18*(1+swing)
            p((x-4,8,x+4,8,x,13),2,1)
        else:
            for x in (5,30):
                tank(x,6,17,19,7)
                r((x+6,25,x+10,31),2,1)
            l((13,31,38,31,38,28,58,28),1,3)
        tank(58,11,31,23,8)
        r((68,3,79,10),2,1)
        l((73,10,73,27),1,2)
        w=(9,4,9,4)[f]
        l((73-w,26+swing,73+w,26-swing),1,2)
        l((65,21+swing,78,21-swing),0)
        spout(89,19,101,27)
        o((99,28+f,102,31+f),3,1)
    elif stop in ('trade-spark','trade-cider','trade-clear','trade-strain'):
        tank(8,6,28,28,10)
        if stop=='trade-cider':
            l((20,6,20,2,44,2,44,9),1,2)
            o((43,10+f,45,12+f),2)
            l((14,29,30,29),1,2)
            bubbles(14,26,10)
            dial(66,17)
            r((63,24,69,34),2,1)
            fruit(93,26,8)
        elif stop=='trade-spark':
            dial(22,8)
            l((36,24,54,24,54,10,62,10),1,3)
            tank(62,6,35,28,8)
            bubbles(72,27,12)
            shine(102,9)
        else:
            spout(36,19,47,22)
            r((45,10,76,32),2,1)
            for a in range(49,75,5):
                r((a,8,a+3,34),0,1)
                l((a+1,13+f*3,a+1,17+f*3),3)
            if stop=='trade-strain':
                calyx(22,22)
                l((48,4,77,4,77,13),2,2)
            else:
                l((13,29,30,29),1,2)
            spout(77,12,95,18)
            glass(95,34,13,5+f)
            o((94,18+f,96,19+f),3)
    elif stop=='trade-crush':
        fruit(14,8)
        p((3,11,25,11,19,20,9,20),2,1)
        r((8,19,21,31),3,1)
        for a in (11,18):
            o((a-3,20,a+3,26),0,1)
            l((a-2,23+swing,a+2,23-swing),1)
        l((19,29,41,29),1,2)
        r((43,16,73,33),3,1)
        for x in range(45,73,5):
            l((x,17,x,32),1)
        for y in (20,28):
            r((41,y,75,y+2),2,1)
        r((56,5,60,15),1)
        r((44,11+f,72,15+f),2,1)
        l((43,4+swing,74,4-swing),1,3)
        l((73,30,83,30),1,2)
        o((83,29+f,85,31+f),3)
        glass(95,34,17,6+f)
    elif stop=='trade-flor':
        for x,y in ((10,18),(21,18),(30,18),(16,13),(26,12)):
            calyx(x,y)
        crate(5,22,30)
        r((58,29,91,34),2,1)
        y=17+swing
        r((71,y,77,30),1)
        p((53,y-4,95,y-4,86,y+2,62,y+2),2,1)
        for x in (65,74,83):
            calyx(x,y-8)
        dial(74,26)
        shine(101,9)
    elif stop=='trade-steep':
        calyx(13,13)
        calyx(23,19)
        crate(4,22)
        tank(43,14,38,20,4)
        o((43,11,81,19),3,1)
        steam(49,10)
        l((63,17,72+swing*7,2),1,3)
        l((63,17,72+swing*7,2),2)
        for i in (51,70):
            l((i,15+swing,i+4,15-swing),1)
        spout(81,22,95,28)
        o((94,28+f,96,30+f),3)
    elif stop=='trade-release':
        glass(15,34,25,14)
        r((40,7,76,34),2,1)
        r((43,9,73,23),0,1)
        l((46,19,52,19,56,12,60,19,63+f*2,19),1)
        o((45,26,50,31),3,1)
        l((58,28,70,28),1,2)
        if academy=='carbonated':
            r((88,14,100,34),3,1)
            dial(94,11)
            bubbles(8,30,9)
        elif academy=='regional':
            r((81,25,106,34),2,1)
            p((83,25,100,14,102,25),0,1)
            l((88,11,98,2),1,3)
            o((87,13+2*f,89,15+2*f),3)
        else:
            glass(95,34,27,18)
            r((93,3+swing,97,28+swing),0,1)
            for j in range(5,21,3):
                d.point((94,j+swing),1)
    elif stop=='trade-fill':
        belt(3,107)
        for x in (15,37,59,81):
            bottle(x,28)
        r((6,3,91,7),2,1)
        for x in (15,37,59):
            r((x-2,7,x+2,10+swing),1)
            if academy=='carbonated':
                r((x-4,9,x+4,11),2,1)
            r((x-2,15,x+2,17+f),0)
        r((76,7,86,10+swing),3,1)
        crate(91,16,15)
    elif stop=='trade-dispatch':
        crate(4,22)
        crate(8,10)
        l((16,6,16,10+f*2),2,2)
        l((10,11+f*2,26,11+f*2),0)
        x=39+f*2
        r((x,6,x+40,30),2,1)
        r((x+4,9,x+36,26),0,1)
        crate(x+9,12,21)
        p((x+40,11,x+50,11,x+58,21,x+61,21,x+61,30,x+40,30),3,1)
        p((x+44,14,x+49,14,x+54,20,x+44,20),0,1)
        for u in (x+9,x+50):
            o((u-5,25,u+5,35),1)
            o((u-2,28,u+2,32),0)
            d.point((u+swing,30),2)
        for y in (12,19,26):
            l((x-6,y,x-3,y),1)
    elif stop=='trade-receiving':
        crate(5,21)
        crate(5,9)
        r((41,7,66,34),2,1)
        r((44,10,63,31),0,1)
        r((49,5,58,11),3,1)
        for j in range(3):
            y=15+j*6
            l((52,y,60,y),1)
            if f>j:
                l((46,y,48,y+2,51,y-2),2)
        for y in (3,20):
            l((69,18,73,18,73,y+5,79,y+5),1)
            crate(81,y,24)
    elif stop=='trade-retail':
        r((10,10,101,34),2,1)
        r((15,13,96,32),0,1)
        if academy not in SHOP:
            for x in range(7,99,9):
                r((x,3,x+9,10),3 if x%2 else 0,1)
                d.pieslice((x,6,x+9,15),0,180,3 if x%2 else 0,1)
        else:
            r((9,4,102,10),1)
            for x in range(14,101,9):
                r((x,6,x+3,8),3)
        for x in range(23,75,12):
            bottle(x,32)
        r((79,18,92,28),2,1)
        r((76,28,95,32),3,1)
        l((82,21,89,21),0)
        shine(23+12*f,17)
    elif stop=='trade-sommelier':
        # The distributor's second consignment goes straight to table service.
        if academy in ('coffee','tea'):
            r((11,4,50,34),2,1)
            r((20,16,47,31),0,1)
            r((16,7,44,12),3,1)
            r((30,15,36,18),1)
            l((33,19,33,22+f),3)
            r((26,24,40,30),3,1)
            if academy=='tea':
                o((7,11,53,34),3,1)
                p((49,23,63,12,59,23,47,30),3,1)
                r((19,8,40,12),2,1)
            o((82,19,97,30),0,1)
            o((85,21,94,27),2,1)
            p((63,18,89,18,86,30,82,33,70,33,66,30),0,1)
            o((63,15,89,21),3,1)
            steam(69,12)
            l((59,33,94,33),1,2)
        else:
            if academy=='beer':
                tank(12,8,27,26,7)
                spout(38,11,63,14)
            else:
                p((11,17,34,4,44,5,56,10,55,15,42,11,22,31),3,1)
                p((21,12,29,8,37,20,29,26),0,1)
                l((23,13,29,10),2,2)
                l((55,13,64,20),3,2)
            x=64
            if academy=='wine':
                glass(x,34,14,5+f,9)
            elif academy=='spirits':
                glass(x,34,11,3+f)
                p((84,20,99,20,93,26,98,34,85,34,90,26),2,1)
            else:
                glass(x,34,18,9+f)
                if academy=='beer':
                    r((58,19-f,70,24-f),0)
            l((x,15 if academy=="beer" else 19,x,30+f if academy=="spirits" else 23+f),3)
            if academy!='spirits':
                o((79,27,107,34),0,1)
                o((85,18,100,30),3,1)
                l((91,18,91,15,94,16),1,2)
                shine(91,9)
    else:
        raise ValueError(stop)
    return im, palette
