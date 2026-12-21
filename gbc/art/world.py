"""Draw the nine connected 20 x 18 campus maps at native resolution.

All positions in SPOTS and collision masks are 8px cells. Shapes are in pixels.
The shade plane and the per-tile CGB palette plane are painted independently.
"""
from math import cos, sin, pi
from random import Random

from PIL import Image, ImageDraw


SPOTS = [
    [(7, 7)], [(9, 7)], [(12, 7), (6, 7)],
    [(4, 7), (14, 7)], [(12, 7)], [(4, 7), (15, 13), (15, 7)],
    [(5, 7), (13, 11)], [(12, 7), (8, 12)], [(14, 7), (6, 12)],
]


def spots(i):
    return SPOTS[i]


LEAF, WATER, SAND, JADE, RED, OAK, GOLD, HUD = range(8)
COLORS = [
    ['163b3e', '287158', '75ad4e', 'd4e970'],
    ['112e52', '255e8a', '40afbd', 'aff8e0'],
    ['693e37', 'be7851', 'ecb878', 'ffe4a0'],
    ['132b42', '1a5361', '399684', 'a4e8af'],
    ['461f39', 'a73446', 'f36244', 'ffe3a0'],
    ['302439', '844338', 'db8751', 'ffe198'],
    ['202536', '80523d', 'efa73c', 'fff2ac'],
    ['132839', '28605d', 'e5a643', 'fff4d2'],
]


class Map:
    def __init__(self, i):
        self.i = i
        self.rng = Random(301 + i)
        self.shades = Image.new('L', (160, 144), 1)
        self.draw = ImageDraw.Draw(self.shades)
        self.pals = Image.new('L', (20, 18), LEAF)
        self.paint = ImageDraw.Draw(self.pals)
        self.mask = [['#'] * 20 for _ in range(18)]

    def zone(self, x, y, w, h, pal, walk=None):
        self.paint.rectangle((x, y, x+w-1, y+h-1), pal)
        if walk is not None:
            for row in self.mask[max(0, y):y+h]:
                for a in range(max(0, x), min(20, x+w)):
                    row[a] = '.' if walk else '#'

    def box(self, x, y, w, h, shade):
        self.draw.rectangle((x, y, x+w-1, y+h-1), shade)

    def line(self, x, y, u, v, shade):
        self.draw.line((x, y, u, v), shade)

    def dot(self, x, y, shade):
        self.draw.point((x, y), shade)

    def oval(self, x, y, w, h, shade, edge=None):
        self.draw.ellipse((x, y, x+w-1, y+h-1), shade, edge)

    def stamp(self, x, y, pattern):
        for j, row in enumerate(pattern.split()):
            for i, shade in enumerate(row):
                if shade != '.':
                    self.dot(x+i, y+j, int(shade))

    def exits(self):
        """Small compass inlays at the four navigable map joins."""
        for open_path, x, y, dx, dy in (
            (self.i >= 3, 80, 8, 0, 1), (self.i < 6, 80, 143, 0, -1),
            (self.i % 3, 0, 80, 1, 0), (self.i % 3 != 2, 159, 80, -1, 0)
        ):
            if open_path:
                for a in range(-6, 6):
                    k = int(abs(a + 0.5))
                    for b in range(8):
                        color = (3, 0, 1, 0, 3)[b-k] if 0 <= b-k < 5 else 2
                        self.dot(x + dy*a + dx*b, y + dx*a + dy*b, color)

    def tile_edge(self, x, y, width):
        # A course of shadowed, beveled paving stones.
        self.box(x, y, width, 4, 1)
        for i in range(x, x+width, 8):
            self.box(i+1, y, 7, 1, 3)
            self.box(i+1, y+1, 7, 2, 2)
            self.dot(i+1, y+1, 3)
            self.dot(i+7, y+2, 1)

    def weathervane(self):
        self.zone(13, 1, 2, 3, GOLD)
        self.box(104, 8, 16, 24, 0)
        self.stamp(104, 8, '''
            .......22....... ......2332...... .......22....... ...3...22....22.
            ..23322222222233 .233333333332233 ..23322222222233 ...3...22....22.
            .......22....... ......2332...... .......22....... ......2332......
            .....233322..... ....23333322.... ..223333332222.. .23333322221122.
            0000000000000000 .03220222202220. .03220222202220. .03220222202220.
            .03220222202220. .03220222202220. 0000000000000000 2333333333332222
        ''')

    def glasshouse(self, a, b):
        # Faceted glass vault for the infusion lab and Steep Hall.
        x, y = a*8, b*8
        self.zone(a, b, 8, 4, JADE)
        self.box(x, y, 64, 32, 0)
        for u in range(0, 64, 8):
            self.stamp(x+u, y+3, '.2.2.2.2 22222222 22222222 22122121 12121211 11121110')
        self.oval(x, y+1, 64, 58, 2, 0)
        for w in (62, 48, 28, 4):
            self.draw.ellipse((x+32-w//2, y+3, x+31+w//2, y+59), None, 0)
            self.draw.ellipse((x+32-w//2, y+4, x+30+w//2, y+60), None, 1)
        for w in (44, 56):
            self.draw.arc((x+32-w//2, y+5, x+31+w//2, y+57), 203, 243, 3, 2)
        for h, w in [(10, 44), (20, 58), (29, 64)]:
            self.box(x+32-w//2, y+h, w, 3, 0)
            self.box(x+32-w//2, y+h+1, w, 1, 3)
        self.box(x+26, y, 12, 4, 0)
        self.box(x+27, y+1, 10, 1, 3)

    def dome(self, a, b):
        # Keep the existing facade below the roof.
        facade = self.shades.crop((a*8, (b+4)*8, (a+8)*8, 144))
        self.glasshouse(a, b)
        self.shades.paste(facade, (a*8, (b+4)*8))

    def lamp_trim(self, x, y, n):
        for j in range(n):
            u = x + 8*j
            self.line(u, y, u+4, y+3, 1)
            self.line(u+4, y+3, u+7, y, 1)
            self.stamp(u+3, y+2, '.0. 020 232 .2.')

    def finish(self):
        self.exits()
        for x, y in spots(self.i):
            self.mask[y][x] = '#'
        self.zone(0, 0, 20, 1, HUD, False)
        self.box(0, 0, 160, 8, 0)
        result = Image.new('P', (160, 144))
        palettes = [row.copy() for row in COLORS]
        if self.i == 5:
            palettes[LEAF][3] = 'fff24c'  # ripe lemons among the dark leaves
        colors = bytes.fromhex(''.join(c for pal in palettes for c in pal))
        result.putpalette(colors)
        attrs = self.pals.resize(result.size, Image.Resampling.NEAREST)
        result.putdata([s+4*p for s, p in zip(self.shades.tobytes(), attrs.tobytes())])
        return result, palettes, [''.join(row) for row in self.mask]

    def lawn(self):
        for y in range(8, 144, 8):
            for x in range(0, 160, 8):
                self.box(x, y, 8, 8, 2)
                self.stamp(x, y, self.rng.choice([
                    '..3..3 .1..1  .11.1  ..11...3',
                    '..1 ..11..1 ...1.1 ...11 .....3',
                    '....3 ...313 ..1.3..1 ...1111',
                    '...3 ..3.3 ...3 .1.1..3 ..11.1',
                    '...1 ....1.1 .....1',
                ]))

    def river(self, left, top, w, h):
        self.zone(left, top, w, h, WATER, False)
        for y in range(top * 8, (top+h) * 8, 8):
            for x in range(left * 8, (left+w) * 8, 8):
                self.box(x, y, 8, 8, 1)
                self.stamp(x, y, self.rng.choice([
                    '..2222 .23..222 .2 .......2 .....2.2 ....2',
                    '00000 ....000 .2...2 ..222 ....2  ...23',
                    '....2 .....3. .2233332 .....3 .....2',
                    '....0 .00.00 .000000 ..0 ....0..0',
                    '00..0000 ..00 ...2 ..2332 22....22 .......2',
                    '......22 2....2 23..2 ..22   ......0 0...00',
                    '..0 .0.0 ...2 ..222 22...222 ......3',
                    '..2 .233322 2.....2 ...0 ....000',
                ]))

    def path(self, left, top, w, h):
        self.zone(left, top, w, h, SAND, True)
        for y in range(top*8, (top+h)*8, 8):
            for x in range(left*8, (left+w)*8, 8):
                self.box(x, y, 8, 8, 2)
                self.stamp(x, y, self.rng.choice([
                    '..333 ...2 .......1 .22..11 .333 ...22 ...1',
                    '1...1 ....33 ..2 .....3 ....333 ..1 11',
                    '.1..1 .333 .....1 ....1 ...33 ...2 .....11',
                    '.....1 ..33 ....3 .......1 .3 ...1',
                    '..3 .33 .2 ...2 ...1 .....333',
                    '....3 .....3 .....1 ..2 ...3',
                ]))

    def stairs(self, x, y, w, h=2):
        self.zone(x, y, w, h, SAND, True)
        x, y, w = x*8, y*8, w*8
        for z in range(y, y+8*h, 4):
            self.box(x, z, w, 4, 2)
            self.box(x, z, w, 1, 3)
            self.box(x, z+3, w, 1, 1)
            for a in range(x + 4 + z % 8, x+w, 12):
                self.dot(a, z+2, 1)
        for u in (x, x+w-3):
            self.box(u, y, 3, h*8, 0)
            self.box(u, y, 2, h*8, 1)
            self.box(u, y, 1, h*8, 3)

    def rail(self, a, b, n):
        self.zone(a, b, n, 1, OAK, False)
        x, y = a*8, b*8
        self.box(x, y, 8*n, 8, 1)
        for p in range(0, n*8, 4):
            self.box(x+p, y+4, 2, 4, 0)
            self.box(x+p+2, y+3, 1, 4, 3)
        self.box(x, y+1, n*8, 1, 3)
        self.box(x, y+3, n*8, 1, 0)
        self.box(x, y+7, n*8, 1, 0)
        for u in range(0, n*8, 16):
            self.stamp(x+u, y, '0000 0330 0220 0000 0310 0210 0210 0000')

    def bush(self, a, b, n, flowers=False):
        self.zone(a, b, n, 1, RED if flowers else LEAF, False)
        for x in range(a*8, (a+n)*8, 8):
            y = b*8
            self.box(x, y, 8, 8, 0)
            self.stamp(x, y, self.rng.choice([
                '.322.22. 32333222 22222232 21232222 11122121 21111112 111.1111',
                '..22322. .3223232 22322212 21221121 11122111 21111112 1111..11',
            ]))
            if flowers:
                self.stamp(x, y, '..3...1 .323.131 1.3..121 .1.2..1. ..323.12 ...3')

    def tree(self, a, b, fruit=False):
        """Three by four tiles. The trunk and its shadow sit below the crown."""
        x, y = a*8, b*8
        self.zone(a, b, 3, 4, LEAF, False)
        self.oval(x, y+14, 24, 16, 1)
        self.box(x, y+27, 24, 5, 2)
        self.oval(x+3, y+25, 19, 6, 1)
        self.oval(x+6, y+25, 13, 5, 0)
        self.stamp(x+7, y+20, '002000020 .0100010 ..02110 ..02110 ..02110 ..02100 .0211100 021101100')
        self.oval(x+1, y+3, 22, 21, 0)
        for dx, dy in [(7,16), (0,13), (14,12), (6,11), (1,7), (13,6), (5,4), (8,0)]:
            self.stamp(x+dx, y+dy, '''
                ...0000... .00222200. 0233232220 0322321120
                0222211210 0212121110 .01111010. ...0000...
            ''')
        if fruit and self.i == 5 and a == 14:
            for u in (x+2, x+13):
                self.stamp(u, y+8, '...2... .222..2 0333330 3333330 3333320 3333200 0333000 .00000.')
        elif fruit:
            for dx, dy in [(5,10), (13,15), (14,4), (3,17), (10,8), (18,11)]:
                self.stamp(x+dx, y+dy, '033. 3330 3300 .00.')

    def lantern(self, a, b):
        self.zone(a, b, 1, 2, GOLD, False)
        self.stamp(a*8, b*8, '''
            ...00... ..0220.. .000000. 01122110 00222200 .033330. .032230. .033330.
            .002200. ..0000.. ...20... ...10... ...20... ..0110.. .022110. .000000.
        ''')

    def urn(self, a, b):
        self.zone(a, b, 1, 1, RED, False)
        self.stamp(a*8, b*8, '''
            .32..23. 23223322 12322232 .111211. 03333330 .011110. .021110. ..0000..
        ''')

    def hall(self, a, width, roof=JADE, windows=GOLD):
        """Cut stone arcade with a tiled or glass roof and tall mullioned lights."""
        x, w = a*8, width*8
        self.zone(a, 2, width, 3, roof, False)
        self.zone(a, 5, width, 3, SAND, False)
        self.box(x, 16, w, 24, 0)
        for j in range(4):
            y = 18+j*5
            d = 8-j*2
            self.box(x+d, y, w-2*d, 4, 1)
            self.box(x+d, y, w-2*d, 1, 2)
            for u in range(x+d+1, x+w-d, 8):
                self.stamp(u, y, '32 22..2 21..1 01..0')
        self.box(x+8, 15, w-16, 1, 0)
        self.box(x+8, 16, w-16, 1, 3)
        self.box(x, 38, w, 1, 3)
        self.box(x, 40, w, 24, 1)
        for u in range(x, x+w, 16):
            self.zone(u//8+1, 5, 1, 3, windows)
            self.stamp(u, 40, '''
                00000000 33333333 21111112 22333332 11222211 02321210 02321210 02321210
                02321210 02321210 02321210 02321210 02321210 02321210 02321210 02321210
                02321210 13333331 01222210 33333333 22222222 11111111 02222220 00000000
            ''')
            self.stamp(u+8, 40, '''
                00000000 22222222 11111111 11100111 11022011 10233201 10233201 02300320
                03033030 03300330 00000000 03200230 03200230 03200230 02200220 02200220
                01200210 00000000 22222222 11111111 10000111 10000111 11111111 00000000
            ''')

    def arch(self, a, roof=RED):
        self.zone(a-2, 2, 5, 3, roof, False)
        self.zone(a-2, 5, 5, 3, SAND, False)
        self.zone(a-1, 5, 3, 3, OAK)
        x = 8*a+4
        for dy, d in enumerate([0, 2, 3, 5]):
            self.draw.polygon([(x-20, 35+dy), (x-1, 18+dy), (x+19, 35+dy)], [0, 3, 0, 1][dy])
        self.oval(x-6, 25, 11, 11, 2, 0)
        self.stamp(x-4, 26, '...3... ..333.. ..333.. .33.33. 33...33 ..333.. ...3...')
        self.box(x-20, 37, 40, 3, 0)
        self.box(x-19, 38, 38, 1, 3)
        self.oval(x-12, 40, 24, 24, 0)
        self.oval(x-10, 42, 20, 20, 2)
        self.oval(x-8, 44, 16, 16, 0)
        self.box(x-12, 51, 24, 13, 0)
        self.box(x-10, 51, 20, 13, 2)
        self.box(x-8, 51, 16, 13, 0)
        for u in (x-7, x+1):
            self.box(u, 52, 6, 11, 1)
            self.box(u+1, 53, 4, 5, 0)
            self.box(u+1, 54, 4, 4, 2)
        for dx in (-3, 2):
            self.dot(x+dx, 60, 3)
        self.stamp(x-5, 45, '...2332... ..232232.. .23.22.32. 22..22..22 2...22...2 2222222222')
        self.box(x-2, 40, 4, 4, 3)

    def globe(self, a, b):
        self.zone(a, b, 3, 3, HUD, False)
        x, y = 8*a, 8*b
        self.box(x, y, 24, 24, 0)
        self.box(x, y, 1, 24, 2)
        self.box(x+23, y, 1, 24, 2)
        self.oval(x+1, y, 22, 22, 2, 0)
        self.oval(x+3, y+2, 18, 18, 1, 0)
        self.stamp(x+5, y+4, '''
            ....33...22 .3333...2222 322222...2222 .2222.....22 .22..2..222
            ..2....222222 ...22..2222222 ....22..2222 .222222.222 ......2..22
            ...222..22 ...22...2 ...2 ....2
        ''')
        self.line(x+4, y+18, x+19, y+3, 2)
        self.line(x+5, y+18, x+20, y+3, 3)
        self.box(x+9, y+21, 6, 2, 2)
        self.box(x+6, y+23, 12, 1, 0)

    def barrel(self, a, b):
        self.zone(a, b, 2, 2, OAK, False)
        self.stamp(a*8, b*8, '''
            ...0000000000... ..022333333220.. .03321111112330. .02222222222220.
            .01111111111110. 0022212212212100 0111111111111110 0032222222222100
            0022212212111100 0032212212111100 0022212212111100 0000000000000000
            .03222222222110. .01221221211110. ..011111111110.. ...0000000000...
        ''')

    def north(self):
        # The viaduct threads through all three upper rooms.
        self.zone(0, 1, 20, 2, JADE)
        for x in range(0, 160, 16):
            self.box(x, 8, 16, 16, 0)
            self.box(x, 8, 16, 1, 2)
            self.box(x, 10, 16, 1, 2)
            self.oval(x+2, 12, 12, 20, 2)
            self.oval(x+3, 14, 10, 20, 1)
            self.box(x, 13, 2, 11, 1)
        self.path(8, 8, 4, 10)
        self.stairs(8, 11, 4)
        start = 0 if self.i else 3
        width = 17 if self.i != 1 else 20
        self.path(start, 8, width, 4)
        self.tile_edge(start*8, 64, width*8)
        self.tile_edge(24, 92, 40)
        self.tile_edge(96, 92, 40)
        for a in (0, 17):
            for b in (3, 12, 16):
                self.tree(a, b, self.i != 1)
        for a in (3, 12):
            self.bush(a, 12, 5, True)
            self.bush(a, 13, 5)
        for a in (7, 12):
            self.lantern(a, 11)
        for a in (3, 5, 13, 15):
            self.bush(a, 16, 2)
        self.hall(3, 14, [RED, JADE, JADE][self.i], [GOLD, GOLD, WATER][self.i])
        if self.i == 0:
            self.arch(9, JADE)
            self.weathervane()
            self.tree(0, 7, True)
            self.tree(3, 13, True)
            self.tree(13, 13, True)
            self.barrel(15, 6)

        elif self.i == 1:
            self.dome(6, 1)
            self.globe(8, 1)
            self.zone(8, 6, 3, 2, GOLD)
            self.box(64, 48, 24, 16, 0)
            self.box(64, 50, 24, 14, 1)
            self.stamp(66, 51, '''
                .00000000..00000000. 03333333300333333330 03333333300333333330
                03111113300331111130 03333333300333333330 03111113300331111130
                03333333300333333330 03111333300333311130 03333333300333333330
                02222222200222222220 00000000022000000000 ..1111111111111111..
            ''')
            for a in (4, 14):
                self.lantern(a, 6)
                self.urn(a+1, 7)
            self.river(3, 13, 4, 5)
            self.river(13, 13, 4, 5)
        else:
            self.dome(3, 1)
            self.arch(12, JADE)
            self.counter(11, 6, 3)
            self.zone(12, 5, 1, 2, WATER)
            self.stamp(96, 40, """
                00000000 00000000 00000000 00333300 00032000 00032000 00031000 00331200
                03311120 03322120 03233220 03223220 01222210 00111100 00000000 11111111
            """)
            self.tree(17, 7, True)

            self.bush(3, 7, 3)
            self.urn(10, 7)
            self.urn(14, 7)
            for a in (3, 13):
                self.bush(a, 14, 4)
                self.bush(a, 16, 4, True)
                self.bush(a, 17, 4)

    def vine(self, a, b):
        self.bush(a, b, 6)
        self.bush(a, b+1, 6)
        for x in (a, a+2, a+4):
            self.zone(x, b+1, 1, 1, RED)
            self.stamp(x*8, b*8+8, '''
                ..00.2.. .21202.. 02020210 01011110 .021210. .011110. ..0210.. ...00...
            ''')
        self.box(a*8, b*8+3, 48, 1, 0)
        for x in (a, a+5):
            self.box(x*8+2, b*8+2, 3, 16, 0)
            self.box(x*8+3, b*8+2, 1, 15, 2)
            self.box(x*8+2, b*8+2, 3, 1, 3)

    def cellar(self):
        self.path(8, 1, 4, 17)
        self.path(2, 8, 18, 4)
        self.tile_edge(16, 64, 48)
        self.hall(0, 8, RED, GOLD)
        self.arch(4)
        self.stamp(30, 24, """
            ..00000000.. .0322200320. 002222022200 002330000300 030003003000 022302302300
            023302302300 000300030000 .0023002300. ..00030000.. ...002300... ....0000....
        """)
        self.barrel(0, 7)
        self.barrel(0, 9)
        self.barrel(6, 6)
        self.stairs(8, 2, 4)
        for b in (1, 4, 12, 15):
            self.vine(13, b)
        for a in (7, 12):
            self.lantern(a, 11)
        self.tree(0, 11)
        self.tree(4, 13)
        self.bush(3, 12, 4, True)
        self.bush(0, 16, 4)
        self.rail(12, 6, 8)
        self.path(12, 7, 7, 1)
        self.urn(19, 7)
        self.urn(13, 7)
        self.urn(16, 7)

    def compass(self):
        self.river(0, 1, 20, 17)
        self.path(8, 1, 4, 17)
        self.path(0, 8, 20, 4)
        for a in (0, 14):
            self.rail(a, 7, 6)
            self.rail(a, 12, 6)
            for u in (a, a+1, a+4, a+5):
                self.urn(u, 7)
        self.stairs(8, 2, 4)
        self.stairs(8, 16, 4)
        self.oval(31, 37, 98, 94, 0)
        self.oval(32, 36, 96, 91, 2)
        self.oval(32, 35, 96, 90, 3)
        self.oval(32, 34, 96, 90, 0)
        self.oval(32, 33, 96, 90, 1)
        # The outline of the island stays inside the shore tiles.
        for j, half in enumerate((3, 4, 5, 6, 6, 6, 6, 6, 6, 5, 4, 3)):
            self.zone(10-half, 4+j, 2*half, 1, SAND, True)
        for r, c in ((46, 3), (44, 2), (42, 1), (41, 3), (33, 1), (32, 0),
                     (30, 3), (29, 1), (27, 0), (26, 2), (24, 1), (23, 2)):
            self.oval(80-r, 80-r, r*2, r*2, c)
        for a in range(0, 32):
            dx, dy = cos(a*pi/16), sin(a*pi/16)
            self.line(80+int(dx*34), 80+int(dy*34), 80+int(dx*41), 80+int(dy*41), 2)
            self.oval(79+int(dx*37), 79+int(dy*37), 2, 2, 1)
        for a in range(8):
            q = a*pi/4
            radius = 29 if a % 2 == 0 else 21
            tip = (80+round(cos(q)*radius), 80+round(sin(q)*radius))
            for direction, fill in ((-1, 0), (1, 3)):
                angle = q + direction*pi/8
                edge = (80+round(cos(angle)*10), 80+round(sin(angle)*10))
                self.draw.polygon([(80, 80), tip, edge], fill, 0)
        self.oval(74, 74, 13, 13, 3, 0)
        self.oval(76, 76, 9, 9, 1, 0)
        self.oval(78, 78, 5, 5, 2)
        self.dot(79, 79, 3)
        self.globe(8, 4)
        for a in (3, 16):
            self.lantern(a, 6)
            self.lantern(a, 12)
        for a in (7, 12):
            self.lantern(a, 2)
            self.lantern(a, 15)
        for a in (0, 17):
            self.tree(a, 1)
            self.tree(a, 14)
        for a in (0, 1, 18, 19):
            self.urn(a, 12)

    def garden(self):
        self.path(8, 1, 4, 17)
        self.path(0, 8, 18, 4)
        self.tile_edge(0, 64, 64)
        self.tile_edge(96, 64, 48)
        self.hall(12, 8, JADE, WATER)
        self.dome(12, 1)
        self.tree(17, 7)
        self.tree(1, 1, True)
        self.tree(4, 1, True)
        self.bush(1, 5, 6, True)
        self.river(1, 6, 6, 2)
        self.zone(2, 6, 4, 1, HUD)
        self.box(16, 48, 32, 8, 0)
        self.box(16, 49, 32, 5, 2)
        self.box(16, 49, 32, 1, 3)
        self.box(16, 53, 32, 2, 1)
        for x in (16, 29, 41, 45):
            self.stamp(x, 48, '000 230 220 220 220 120 110 000')
        self.stamp(33, 48, '...00 ...0 ..00 .00 ..00 .00 .000 .330 .332.3 3232..3 .3222.2 3.323 .23223 .332.3')
        self.stairs(8, 2, 4)
        self.bush(0, 12, 6, True)
        for b in (13, 15, 17):
            self.bush(0, b, 7)
        self.tree(14, 10, True)
        self.path(12, 14, 5, 2)
        self.tree(17, 11, True)
        self.bush(13, 16, 7, True)
        for a in (7, 12):
            self.lantern(a, 6)
            self.lantern(a, 12)
        self.lantern(18, 6)
        self.urn(16, 7)

    def awning(self, a, b, n, pal):
        self.zone(a, b, n, 4, pal, False)
        x, y = a*8, b*8
        self.box(x, y, n*8, 32, 0)
        self.box(x+1, y+1, n*8-2, 30, 1)
        for j in range(n):
            u = x+j*8
            shade = 2 if j % 2 == 0 else 3
            self.box(u+1, y+3, 6, 17, shade)
            self.box(u, y+6, 8, 13, shade)
            self.box(u, y+7, 1, 12, shade-1)
            self.oval(u, y+15, 8, 9, shade, 0)
            self.box(u, y+14, 8, 4, shade)
            self.box(u+1, y+16, 6, 1, shade-1)
            self.box(u+2, y+22, 4, 1, shade-1)
            self.box(u+1, y+24, 6, 8, 0)
        self.lamp_trim(x, y+22, n)
        for u in (x+1, x+n*8-4):
            self.box(u, y+22, 3, 10, 0)
            self.box(u+1, y+23, 1, 9, 2)

    def counter(self, a, b, n):
        self.zone(a, b, n, 2, OAK, False)
        for j in range(n):
            x, y = (a+j)*8, b*8
            self.stamp(x, y, '''
                00000000 12222222 12222222 12222222 12222222 12222222 33333333 00000000
                22212221 21112111 21112111 21112111 21112111 21112111 22222222 00000000
            ''')
            if j % 2 == 0:
                self.stamp(x, y-5, '..000... ..030... ..020... .01210.. .02210.. .03330.. .02320.. .01110.. .00000..')
            else:
                self.stamp(x, y-2, '00000000 03333330 .023320. ..0000.. ...00... ..0000..')

    def market(self):
        self.path(8, 1, 4, 12)
        self.path(1, 8, 19, 4)
        self.river(0, 13, 20, 5)
        self.rail(0, 12, 20)
        self.tile_edge(8, 92, 152)
        self.tile_edge(8, 64, 56)
        self.tile_edge(96, 64, 64)
        self.awning(2, 2, 6, RED)
        self.counter(2, 6, 6)
        self.tree(-1, 2, True)
        self.tree(-2, 7)
        self.tree(12, 1, True)
        self.tree(16, 2, True)
        self.bush(12, 6, 8, True)
        self.bush(12, 7, 8)
        self.lantern(12, 6)
        self.lantern(17, 6)
        self.urn(1, 7)
        self.urn(7, 7)
        self.urn(4, 12)
        self.urn(9, 12)
        self.urn(15, 12)
        self.boat(10, 14)

    def boat(self, a, b):
        self.zone(a, b, 6, 2, WATER)
        x, y = 8*a, 8*b
        for j in range(7):
            self.oval(x, y+j, 48, 10, (0, 3, 2, 1, 2, 1, 0)[6-j])
        self.oval(x+2, y, 44, 10, 0, 3)
        for dx in (9, 21, 33):
            self.box(x+dx, y+1, 4, 8, 1)
            self.box(x+dx+1, y+1, 3, 8, 2)
        self.line(x+26, y+2, x+18, y+13, 3)

    def gate(self):
        self.river(0, 1, 20, 17)
        self.path(8, 1, 4, 17)
        self.path(0, 8, 20, 4)
        for a in (0, 12):
            self.tile_edge(a*8, 64, 64)
            self.tile_edge(a*8, 92, 64)
            for x in range(a*8, a*8+64, 8):
                self.box(x, 68, 1, 24, 1)
                self.box(x+1, 68, 1, 24, 3)
                self.dot(x+4, 69, 0)
                self.dot(x+4, 90, 0)
            self.rail(a, 7, 8)
            self.rail(a, 12, 8)
            for dx in (0, 3, 4, 7):
                self.urn(a+dx, 7)
                self.urn(a+dx, 12)
        self.zone(12, 6, 1, 2, WATER, False)
        self.stamp(96, 48, """
            ..0000.. ..0220.. .033330. ..0330.. ..0330.. ..0300.. .033310. 03333110
            03111110 03113110 03111110 03111110 01311110 .000000. 22222222 00000000
        """)
        for a in (7, 12):
            self.zone(a, 1, 1, 5, OAK)
            for y in range(8, 48, 8):
                self.stamp(8*a, y, """
                    00000000 03222210 02221110 01111110 00000000 02212220 02112110 01111110
                """)
            self.lantern(a, 3)
        self.stairs(8, 2, 4)
        self.tree(0, 1)
        self.tree(17, 1)
        for a in (3, 16):
            self.lantern(a, 6)
            self.lantern(a, 12)
        for a in (0, 14):
            self.bush(a, 14, 6)
            self.bush(a, 15, 6, True)
            self.bush(a, 16, 6)
            self.tree(a+1, 14)
        self.zone(6, 14, 8, 2, JADE, False)
        self.zone(6, 16, 8, 2, SAND, False)
        self.path(7, 14, 6, 2)
        self.zone(7, 15, 6, 1, JADE, False)
        self.box(56, 120, 48, 8, 0)
        self.zone(8, 14, 4, 1, SAND, True)
        # Double piers below an emerald pediment.
        for u in (48, 96):
            self.box(u, 112, 16, 32, 0)
            self.box(u, 115, 16, 3, 2)
            self.box(u, 115, 16, 1, 3)
            for v in (u+1, u+9):
                self.box(v, 117, 6, 23, 1)
                self.box(v, 118, 4, 22, 2)
                self.box(v, 119, 1, 20, 3)
            for j, c in enumerate((3, 2, 1, 0)):
                self.box(u, 140+j, 16, 1, c)
        self.box(64, 128, 32, 16, 0)
        self.oval(64, 127, 32, 24, 1)
        self.oval(68, 129, 24, 24, 0)
        self.box(64, 120, 32, 8, 0)
        for dy, color in ((0, 0), (1, 3), (2, 1), (4, 2)):
            self.draw.polygon([(50, 123+dy), (79, 116+dy), (109, 123+dy)], color)
        self.box(48, 124, 64, 2, 0)
        self.box(48, 124, 64, 1, 3)
        self.zone(9, 15, 2, 2, GOLD, False)
        self.oval(73, 120, 14, 14, 2, 0)
        self.oval(75, 122, 10, 10, 0, 3)
        self.stamp(77, 123, '..33.. ..33.. .2332. 333333 .2332. ..33.. ..33..')

    def cafe_table(self, a, b):
        self.zone(a, b, 3, 2, RED, False)
        x, y = 8*a, 8*b
        self.box(x, y, 24, 16, 2)
        self.oval(x, y+2, 24, 14, 1, 0)
        self.oval(x, y, 24, 14, 3, 0)
        for dx in (3, 15):
            self.oval(x+dx, y+4, 6, 6, 2, 1)
            self.oval(x+dx+1, y+5, 4, 3, 3)
        self.stamp(x+9, y+1, '.2222. 221212 .2.22. ..11.. ..11.. .1221. .1221. .1111.')

    def terrace(self):
        self.path(8, 1, 4, 16)
        self.path(0, 8, 19, 7)
        self.tree(0, 1)
        self.tree(4, 1)
        self.rail(0, 6, 8)
        self.bush(0, 7, 8, True)
        self.hall(12, 8, RED)
        self.awning(12, 2, 6, JADE)
        self.counter(12, 6, 6)
        self.zone(13, 5, 2, 2, GOLD)
        self.stamp(104, 40, """
            0000000000000000 0000000000222000 0000000000333000 0000000000020000
            0003333333333300 0032222222222200 0032100000021000 0032100000000000
            0032100000000000 0032100000020000 0032100000000000 0032100033333330
            0032100003222300 0333320000323000 0222220000030000 0000000000222000
        """)
        self.river(0, 16, 20, 2)
        self.rail(0, 15, 20)
        self.tile_edge(0, 116, 144)
        self.tile_edge(0, 64, 64)
        self.tile_edge(96, 64, 48)
        for a in (1, 8, 14):
            self.cafe_table(a, 12)
        for a in (5, 12, 17):
            self.urn(a, 15)
        self.tree(17, 11)
        self.tree(18, 7)
        self.lantern(1, 6)
        self.lantern(7, 6)
        self.lantern(18, 6)


def build(i):
    room = Map(i)
    room.lawn()
    (room.north, room.north, room.north, room.cellar, room.compass,
     room.garden, room.market, room.gate, room.terrace)[i]()
    return room.finish()
