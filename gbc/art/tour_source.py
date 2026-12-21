"""Four-frame plates for Source and Cask. Liquid travels left to right."""
from PIL import Image, ImageDraw

# backdrop, ink, product, accent
PALETTES = {
    'water': ['ecf9de','132f50','36abc6','e78937'],
    'milk': ['d6edf3','162d4b','fffceb','397fb1'],
    'juice': ['fff3d4','3c2331','ff9916','218865'],
    'wine': ['ffe9c6','351d3e','ad3356','ce8143'],
    'beer': ['fff5d7','182c39','e9a627','348873'],
    'spirits': ['f6ebce','32253a','cf642c','408c9b'],
}


def draw(stop, academy, frame):
    im = Image.new('L',(112,40))
    d = ImageDraw.Draw(im)
    f=frame%4
    palette=PALETTES[academy].copy()
    lift=(0,2,5,2)[f]
    motion=(-2,0,2,0)[f]
    line=d.line
    dot=d.point

    def r(x,y,a,b,c=0):
        d.rectangle((x,y,a,b),fill=c,outline=1)

    def o(x,y,a,b,c=0):
        d.ellipse((x,y,a,b),fill=c,outline=1)

    def p(points,c=0):
        d.polygon(points,fill=c,outline=1)

    def pipe(x,y,a,b):
        mid=(x+a)//2
        path=[(x,y),(mid,y),(mid,b),(a,b)]
        line(path,1,5)
        line(path,0,2)
        for i in range(x+2*f,a,8):
            line((i,y if i<mid else b,i+1,y if i<mid else b),2,2)

    def bubbles(x,y,w,h,n=9):
        for i in range(n):
            a=x+(i*7)%w
            b=y+(i*19-2*f)%h
            if i%3:
                dot((a,b),0)
            else:
                o(a,b,a+2,b+2)

    def shaft(x,y):
        o(x-6,y-6,x+6,y+6,3)
        a,b=[(0,5),(2,4),(4,4),(4,2)][f]
        for i,j in ((a,b),(-b,a)):
            line((x-i,y-j,x+i,y+j),1)
        o(x-2,y-2,x+2,y+2)
        dot((x-3,y-3),0)

    def tank(x,y,w,h,level=9,foam=False):
        bottom=y+h
        for i in (x+2,x+w-5):
            r(i,bottom-4,i+3,35,3)
        d.rounded_rectangle((x,y,x+w,bottom),4,0,1)
        r(x+2,y+5,x+w-2,bottom-4)
        if y+level<bottom-4:
            d.rectangle((x+3,y+level,x+w-3,bottom-5),2)
            if foam:
                bubbles(x+4,y+level+1,w-8,h-level-7)
                for i in range(x+4,x+w-4,4):
                    o(i,y+level-2+(i+f)%3,i+3,y+level+1)
        line((x+5,y+7,x+5,bottom-7),0)
        line((x+6,y+8,x+6,y+10),0)
        if w>15:
            line((x+1,bottom-3,x+w-1,bottom-3),3)
        for a in range(y+7,bottom-5,4):
            line((x+w-5,a,x+w-3,a),1)
        r(x+w//2-4,y-2,x+w//2+4,y+1,3)
        line((x+2,y+3,x+w-2,y+3),3)

    def meter(x,y):
        r(x-6,y+3,x+6,35,3)
        o(x-8,y-8,x+8,y+8)
        for a,b in [(-5,0),(-4,-4),(0,-5),(4,-4),(5,0)]:
            dot((x+a,y+b),1)
        line((x,y+2,x+motion,y-4),1,2)
        o(x-1,y+1,x+1,y+3,2)
        r(x-4,y+10,x+4,y+12)
        d.rectangle((x-3,y+11,x+f,y+11),2)

    def plates(x,y,n=6):
        w=n*3
        r(x,y+2,x+w+3,32,1)
        for i in range(n):
            a=x+2+i*3
            r(a,y,a+3,31,2 if i==f+1 else 3)
            line((a+1,y+2,a+1,28),0)
        for j in (y+4,26):
            r(x-1,j,x+w+4,j+2)

    def belt(a=3,b=109):
        r(a,30,b,35,1)
        for x in range(a+2+f,b-3,6):
            o(x,31,x+3,34,0)
        for x in [a+3,b-5]:
            r(x,35,x+2,37,3)

    def drops(x,y,h):
        for n in range(2*f,h,8):
            line((x,y+n,x,y+n+2),2,2)
            dot((x+1,y+n+2),1)

    def bunch(x,y):
        line((x,y+2,x+3,y-3),1,2)
        p([(x+1,y),(x-2,y-4),(x-6,y-4),(x-4,y-1)],3)
        for j in range(3):
            for i in range(3-j):
                a=x+4*i+2*j-6
                b=y+4*j
                o(a,b,a+5,b+5,2)
                dot((a+2,b+1),0)

    def basket(x,y,w):
        r(x,y,x+w,y+10,3)
        for i in (y+3,y+7):
            line((x,i,x+w,i),1)
        for i in [x+2,x+w-4]:
            r(i,y,i+2,y+10)

    def barrel(x,y):
        p([(x,y+6),(x+6,y+1),(x+16,y),(x+27,y+2),(x+31,y+8),
           (x+31,y+19),(x+26,y+25),(x+14,y+26),(x+4,y+25),(x,y+21)],3)
        for h in range(5,26,4):
            line((x+4,y+h,x+22,y+h-1),1)
        for w in [5,14]:
            d.arc((x+w,y,x+w+9,y+25),100,265,1,2)
        o(x+15,y+1,x+33,y+25,1)
        o(x+17,y+3,x+31,y+23,3)
        for i in (-4,0,4):
            line((x+24+i,y+5,x+24+i,y+21),1)
        o(x+22,y+14,x+26,y+18,0)
        for a in [x+2,x+20]:
            r(a,y+25,a+7,y+28,1)

    def sample(x,y,c=2):
        p([(x-6,y),(x-7,y+7),(x-5,y+11),(x,y+13),(x+5,y+11),
           (x+7,y+7),(x+6,y)])
        p([(x-7,y+5),(x+7,y+5),(x+5,y+10),(x,y+13),(x-5,y+10)],c)
        line((x-4,y+2,x-3,y+8),0)
        line((x,y+13,x,y+18),1,2)
        line((x-5,y+19,x+5,y+19),1)

    def steam(x,y):
        for a in (x-8,x,x+8):
            line([(a,y),(a-1,y-2),(a+1,y-5),(a+motion,y-7)],3)

    # Shared ledge. Small bevels beneath the equipment ground each machine.
    line((3,36,108,36),1)
    line((9,38,32,38),3)
    line((51,38,93,38),3)
    if stop=='source-spring':
        p([(1,21),(14,3),(22,15),(27,9),(41,25),(1,34)],3)
        p([(8,12),(14,3),(19,12),(15,10),(13,13),(11,10)])
        p([(2,25),(17,19),(24,23),(40,19),(42,35),(1,35)],2)
        for i in range(4):
            a=4+i*8+f
            line((a,26+i%2*5,a+5,26+i%2*5),0)
        r(36,13,55,33)
        p([(32,13),(46,4),(60,13)],3)
        for i in range(40,55,3):
            line((i,20,i,30),1)
        pipe(55,24,81,12)
        tank(79,6,27,26,10+motion)
    elif stop=='source-filter':
        pipe(3,8,17,12)
        pipe(33,28,56,10)
        pipe(74,28,97,18)
        for i,x in enumerate((13,54)):
            tank(x,5,20,28,6)
            for y,c in [(19,3 if not i else 1),(25,1)]:
                d.rectangle((x+3,y,x+17,y+3),c)
                for a in range(x+4,x+17,3):
                    dot((a,y+1),0)
            drops(x+9,12,6)
        meter(98,18)
    elif stop=='source-uv':
        pipe(4,27,19,18)
        pipe(75,18,102,27)
        for x in (21,67):
            r(x,24,x+6,35,3)
        r(17,10,77,27,2)
        for x in (17,74):
            r(x,8,x+4,29,3)
        r(24,16,71,21)
        line((26,18,69,18),3,2)
        for x in range(26+f*2,71,8):
            line((x,12,x-2,14),0)
            line((x,23,x-2,25),0)
        for x in (30,45,60):
            line((x-2,6,x,3,x+2,6),3)
        meter(98,19)
    elif stop in ('source-juice-heat','source-milk-heat'):
        pipe(4,27,17,17)
        pipe(29,17,53,11)
        pipe(53,11,75,22)
        pipe(92,18,106,26)
        plates(12,11)
        plates(72,10)
        steam(22,9)
        for a,b in ((5,0),(0,5),(4,4),(4,-4)):
            line((103-a,11-b,103+a,11+b),3)
        o(101,9,105,13,3)
        meter(52,19)
    elif stop=='source-chill':
        # Cluster, plate cooler and insulated farm silo.
        pipe(22,29,46,17)
        pipe(61,17,78,13)
        for a in [4,12,20]:
            r(a,4,a+5,17,3)
            line((a+2,7,a+2,14),2)
            line((a+2,17,a+2,22,17,29),1,2)
        o(12,25,23,32,3)
        plates(42,9)
        tank(76,6,29,26,12+motion)
        for j in [12,20,28]:
            line((76,j,105,j),3)
    elif stop=='source-cream':
        tank(3,8,20,24)
        pipe(23,20,39,16)
        for j in (12,21):
            pipe(62,j,87,j)
        r(40,26,62,35,3)
        p([(33,16),(47,7),(55,7),(69,16),(59,28),(43,28)],3)
        for j in range(4):
            line((39+j,16+j*2,50+motion,11+j*2,63-j,16+j*2),2)
        line((51,3,51,27),1,2)
        tank(86,8,21,24,7,True)
    elif stop=='source-sort':
        belt()
        basket(3,19,23)
        for x in range(9,108,13):
            a=x+f-2
            o(a-5,19,a+5,29,2)
            line((a-2,21,a,21),0)
        r(43,5,85,8,3)
        for a in (46,62,78):
            r(a,8,a+4,10)
            for b in (-4,0,4):
                line((a+2+b//2,11+f,a+2+b,15+f),3)
        shaft(99,14)
    elif stop=='source-press':
        for x in (10,26):
            o(x-8,17,x+8,33,2)
            for dx,dy in ((5,0),(3,4),(3,-4),(0,5)):
                line((x-dx,25-dy,x+dx,25+dy),0)
        pipe(67,26,92,13)
        r(39,27,74,35,3)
        p([(42,26),(50,19),(56,13),(63,19),(71,26)],3)
        for i in range(-2,3):
            line((56+i,16,56+i*5+motion,25),0)
        y=3+lift
        p([(41,y+9),(45,y+4),(52,y),(61,y),(67,y+4),(71,y+9)],2)
        r(39,y+9,73,y+11,2)
        tank(88,10,19,23,10+motion)
        for i in range(90,106,3):
            dot((i,18),1)
    elif stop in ('source-water-pack','source-juice-pack','source-carton','source-whisky-pack','wine-bottle'):
        belt()
        # Fill nozzle and closure head
        r(10,2,68,6,3)
        r(12,6,18,10)
        drops(15,10,11)
        r(40,6,52,8+f,3)
        r(44,8+f,48,11+f,3)
        for i,x in enumerate((15,46,67,84,101)):
            neck=10 if academy=='wine' else 14
            w=5 if academy=='wine' else 7
            if academy=='milk':
                p([(x-w,29),(x-w,16),(x,12),(x+w,16),(x+w,29)],2)
                line((x-6,16,x+6,16),1)
                if not i:
                    r(x-5,12,x+5,14)
            else:
                p([(x-w,29),(x-w,19),(x-2,16),(x-2,neck),(x+2,neck),(x+2,16),
                   (x+w,19),(x+w,29)],0 if not i else 2)
                if not i:
                    d.rectangle((x-w+1,26-f*2,x+w-1,28),2)
                if i:
                    r(x-3,neck-1,x+3,neck+1,3)
                line((x-w+2,20,x-w+2,26),0)
            if i>=2:
                r(x-w+1,20,x+w-1,25)
                r(x-1,21,x+1,24,3)
        basket(76,19,33)
    elif stop=='wine-pick':
        line((3,4,65,4),1,2)
        for x in (8,62):
            r(x,3,x+2,35,3)
        for x in (20,37,53):
            bunch(x,11+(f*2 if x==53 else 0))
        line((52,8,66,4+lift),1)
        line((52,8,66,10-lift),1)
        for h in (5+motion,11-motion):
            o(65,h-2,72,h+2,3)
        for x in (79,91,102):
            bunch(x,18)
        basket(72,25,36)
    elif stop=='wine-sort':
        belt(4,75)
        for x in range(10,69,17):
            bunch(x+f*2,15)
        p([(30,10-f),(27,6-f),(36,7-f),(37,12-f)],3)
        p([(74,16),(109,16),(99,28),(99,35),(84,35),(84,28)],3)
        r(73,15,109,18)
        bunch(85,4+2*f)
    elif stop in ('wine-crush','source-mill'):
        if academy=='wine':
            bunch(13,16)
            bunch(29,13)
            belt(1,37)
        else:
            for a in (8,17,26):
                line((a,5,a,35),1)
                for y in range(8,30,5):
                    p([(a,y),(a-4,y-5),(a-4,y-1),(a,y+2)],2)
                    p([(a,y),(a+4,y-5),(a+4,y-1),(a,y+2)],2)
        p([(34,2),(76,2),(61,13),(48,13)],3)
        for x in (39,68):
            r(x,13,x+3,35,3)
        r(39,11,71,23)
        shaft(48,17)
        shaft(62,17)
        for i in range(7):
            x=48+i*2
            dot((x,25+(i*3+f)%7),1)
            dot((x+2,25+(i*3+f)%7),2)
        r(46,32,64,35,2)
        pipe(64,32,87,18)
        tank(84,8,22,25,11+motion)
    elif stop in ('wine-ferment','source-ale','source-wash','source-bright','source-mash'):
        pipe(2,21,32,15)
        pipe(67,28,98,16)
        tank(28,6,44,26,8,True)
        meter(97,18)
        if stop=='wine-ferment':
            for i in range(9):
                x=32+i*4
                h=13+(lift if 1<i<7 else 0)
                o(x,h,x+3,h+3,2)
            r(49,1,51,13+lift,3)
            r(39,11+lift,61,14+lift,3)
            bunch(12,7)
        elif stop=='source-ale':
            p([(32,29),(68,29),(50,36)],2)
            line((42,32,57,32),1)
        elif stop=='source-wash':
            # Slatted oak washback and a line of escaping foam.
            for x in range(31,70,5):
                r(x,19,x+4,32,2)
            for h in (20,28):
                r(28,h,72,h+2,3)
            for x in range(33,68,8):
                o(x,4+(x+f)%4,x+3,7+(x+f)%4)
        elif stop=='source-bright':
            r(39,24,60,27,3)
            line((50,27,50,35,16,35,16,31),1,2)
            tank(10,16,12,16,8)
        else:
            for i in range(33,68,4):
                line((i,23,i+1,26),1)
            r(49,2,51,21,3)
            line((42+motion*2,20,58-motion*2,20),1,2)
            if academy=='spirits':
                plates(72,14,4)
    elif stop=='wine-press':
        bunch(15,13)
        basket(3,24,23)
        for x in (33,72):
            r(x,4,x+4,35,1)
        r(30,4,79,8,3)
        r(51,1,57,14+lift,3)
        for h in range(9,15+lift,2):
            line((51,h,57,h-1),1)
        basket(39,21,31)
        for x in range(41,70,5):
            line((x,21,x,31),1)
        r(39,13+lift,70,16+lift,3)
        r(37,31,84,33,2)
        drops(84,33,4)
        sample(98,16)
    elif stop in ('wine-oak','source-oak'):
        if academy=='spirits':
            palette[3]='c78748'
        barrel(3,7)
        barrel(42,7)
        r(67,23,95,25)
        line((74,23,81,23),3)
        drops(94,26,8)
        r(88,30,100,35,2)
        line((83,6,104,6),1)
        for a in range(84,105,5):
            line((a,5,a,9),1)
        o(82+6*f,4,86+6*f,8,2)
    elif stop in ('wine-clear','source-blend'):
        if academy=='wine':
            tank(4,7,23,25,9)
            for i in range(6,25,3):
                dot((i,27),1)
            pipe(27,21,43,16)
            pipe(61,23,83,14)
            plates(42,8)
            meter(85,18)
            sample(102,16)
        else:
            for x in (9,25,41):
                sample(x,16)
            tank(54,8,27,24,10+motion)
            pipe(81,18,98,18)
            drops(60,1,7)
            meter(98,18)
    elif stop=='source-kettle':
        steam(26,9)
        p([(6,12),(46,12),(44,27),(37,34),(15,34),(8,27)],2)
        o(6,9,46,16)
        bubbles(11,13,26,7)
        for i in range(10,41,6):
            p([(i,12),(i-2,8+motion),(i+3,7),(i+4,11)],3)
        pipe(44,25,61,17)
        shaft(65,17)
        pipe(71,17,89,27)
        plates(86,9)
    elif stop=='source-keg':
        pipe(25,11,53,7)
        tank(3,5,24,28,8+f)
        r(50,5,56,14)
        r(49,10,57,13,3)
        d.rounded_rectangle((37,13,69,31),4,3,1)
        for y in (14,20,26,30):
            r(37,y,69,y+1)
        r(34,32,72,35,1)
        pipe(72,32,95,28)
        meter(96,18)
    elif stop in ('source-still','source-coil'):
        p([(18,13),(21,9),(21,5),(24,2),(32,2),(67,11),(67,15),(28,6),
           (26,12),(34,15),(40,21),(40,28),(36,34),(9,34),(4,27),(5,20),(10,15)],2)
        line((9,25,9,20,16,16),0,2)
        r(3,28,41,30,3)
        for x in range(10,37,7):
            p([(x-2,35),(x,31+(x+f)%4),(x+2,35)],2)
        tank(54,9,25,23,6)
        d.rectangle((57,15,76,26),3)
        line((59,16,59,25),0)
        line((15,24,33,24),1)
        line((13+f,20,16+f,20),0)
        for y in (15,19,23):
            line((58,y,75,y+1),1,2)
            line((60+f*4,y,62+f*4,y),0)
        pipe(79,24,90,16)
        drops(90,17,9)
        r(85,26,96,35)
        r(86,32-f,95,35,3)
        if stop=='source-coil':
            meter(103,12)
            line((88,28+f,93,28+f),0)
            for u in (7,16,25):
                line((u,9,u+1,7,u-1,4),3)
    else:
        raise KeyError((stop,academy))

    return im, palette
