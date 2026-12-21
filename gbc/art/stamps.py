"""32-pixel field journal plates. Paper color doubles as a specular highlight."""
from PIL import Image, ImageDraw

PAPER, INK, DYE, LIGHT = range(4)


def palettes():
    return [["fff4d2", ink, dye, light] for ink, dye, light in (
        ("512039", "ef6037", "ffc534"),  # Sunset spritz
        ("172e45", "44a4ac", "f19c2a"),  # River samples
        ("331b39", "a23250", "ffbc47"),  # Grape seal
        ("233733", "b96e32", "e9b86d"),  # Drainage map
        ("123046", "378391", "7ee2dc"),  # Irrigation line
        ("213737", "4a974c", "ffca1b"),  # Citrus
        ("1c2441", "217577", "f6b541"),  # Infusion lab
        ("4c2337", "d76a27", "ffc939"),  # Cup
        ("13343c", "297760", "efb441"),  # Campus Loop
        ("172442", "47618d", "f6ac32"),  # Cap
        ("3c2631", "236a55", "d58d3f"),  # Recipe book
        ("182c3c", "22817c", "ea9c37"),  # Compass
    )]


def glint(d, x, y, color=LIGHT):
    d.line((x-1,y,x+1,y), color)
    d.line((x,y-2,x,y+2), color)


def spritz(d):
    # Lemon wheel, straw, tall glass with an orange gradient.
    d.line((15,15,20,3,25,2), INK, 2)
    d.ellipse((2,2,15,15), LIGHT, INK)
    d.ellipse((4,4,13,13), LIGHT, PAPER)
    for x, y in ((8,4),(4,7),(5,11),(10,12),(12,7)):
        d.line((9,9,x,y), PAPER)
    d.polygon((8,9,24,9,22,29,20,30,12,30,10,29), PAPER, INK)
    d.line((10,10,22,10), LIGHT)
    d.line((17,10,15,16), INK, 2)
    d.polygon((10,13,22,13,20,27,12,27), DYE)
    d.polygon((10,13,22,13,21,18,11,20), LIGHT)
    d.line((11,13,13,12,16,14,19,12,22,13), DYE)
    d.line((12,14,13,23), PAPER)
    d.line((12,28,20,28), INK)
    d.point([(13,25),(16,16),(16,21),(18,18),(19,23),(16,25),(20,15)], PAPER)
    d.point([(14,19),(16,18),(17,19),(19,17),(20,18)], DYE)
    d.point([(14,21),(17,21),(18,20),(18,24)], LIGHT)
    glint(d, 27, 11)
    glint(d, 5, 20, DYE)


def samples(d):
    for x, y, liquid in ((4,3,DYE), (17,6,LIGHT)):
        d.rounded_rectangle((x,y+5,x+10,y+22), 3, PAPER, INK)
        d.rectangle((x+2,y+4,x+8,y+7), PAPER)
        d.line((x+2,y+6,x+2,y+4,x+8,y+4,x+8,y+6), INK)
        d.rounded_rectangle((x-1,y,x+11,y+4), 1, INK)
        d.rectangle((x,y+1,x+10,y+2), DYE)
        for i in range(1,10,3):
            d.point((x+i,y+1), PAPER)
        d.rounded_rectangle((x+1,y+11,x+9,y+21), 2, liquid)
        d.line((x+1,y+11,x+3,y+10,x+7,y+11,x+9,y+10), INK)
        d.line((x+2,y+8,x+2,y+17), PAPER)
        for i in (9,13,17):
            d.line((x+7,y+i,x+9,y+i), INK)
        d.point((x+3,y+19), PAPER)
    d.point([(21,21),(22,19),(23,25),(21,24),(24,22),(22,23)], INK)


def crest(d):
    d.polygon((3,3,11,3,16,1,21,3,28,3,28,16,26,22,22,26,16,30,10,26,6,22,3,16),
              LIGHT, INK)
    d.polygon((5,5,11,5,16,3,21,5,26,5,26,16,24,21,21,25,16,28,11,25,8,21,5,16),
              DYE, INK)
    d.polygon((16,13,15,9,10,7,11,10,14,12,18,11,21,7,18,7,16,10), LIGHT)
    d.line((16,11,15,6), INK)
    for x,y in ((16,22),(13,18),(19,18),(10,14),(16,14),(22,14)):
        d.ellipse((x-3,y-3,x+2,y+2), LIGHT, INK)
        d.point((x-1,y-1), PAPER)
    d.line((4,4,9,4), PAPER)
    d.line((4,5,4,10), PAPER)


def survey(d):
    # A folded map, double river line and a trail ending at the X.
    d.polygon((1,8,11,4,20,7,30,3,30,23,20,27,11,24,1,28), LIGHT, INK)
    d.polygon((2,9,10,6,10,22,2,26), PAPER)
    d.polygon((21,8,29,5,29,22,21,25), PAPER)
    for x,y in ((11,6),(20,8)):
        d.line((x,y,x,y+17), DYE)
    d.line((3,13,5,9,7,11,8,10,9,12), INK)
    d.line((4,14,7,14), DYE)
    d.line((13,6,16,12,14,18,18,25), DYE, 3)
    d.line((13,6,16,12,14,18,18,25), PAPER)
    d.line((23,10,27,14), DYE, 2)
    d.line((27,10,23,14), DYE, 2)
    d.ellipse((4,19,6,21), INK)
    d.line((8,19,9,18), INK)
    d.line((11,17,12,17), INK)
    d.line((15,18,16,19), INK)
    d.line((19,20,20,20), INK)
    d.line((22,19,23,18), INK)
    d.line((24,16,25,15), INK)


def pipe(d):
    d.rectangle((2,7,29,15), DYE, INK)
    d.line((3,9,28,9), LIGHT)
    d.line((3,14,28,14), INK)
    for x in (2,25):
        d.rounded_rectangle((x,5,x+4,17), 1, DYE, INK)
        d.rectangle((x+1,7,x+3,9), LIGHT)
        d.point((x+1,7), PAPER)
        d.line((x+1,15,x+3,15), INK)
    d.polygon((14,6,18,6,16,10,19,10,17,15,15,15,16,12,13,12), PAPER)
    d.line((14,7,12,12,15,12,14,15), INK)
    d.line((19,7,17,9,20,9,18,15), INK)
    d.polygon((16,17,20,24,19,27,17,28,15,28,13,27,12,24), LIGHT, INK)
    d.line((14,23,14,25), PAPER)
    d.line((15,27,17,27,19,24), DYE)
    d.line((9,19,11,21), DYE, 2)
    d.line((21,20,23,18), DYE, 2)
    d.line((12,5,10,2), DYE)
    d.line((20,4,22,2), DYE)


def lemon(d):
    d.polygon((17,11,10,10,6,6,5,2,12,2,16,4,18,8), DYE, INK)
    d.line((10,5,18,10), INK)
    d.polygon((19,11,22,6,26,4,30,4,29,8,25,11), DYE, INK)
    d.line((20,11,26,7), INK)
    d.line((18,12,20,3), INK, 2)
    d.polygon((3,24,4,19,7,14,12,11,16,10,22,10,24,9,27,10,28,12,26,15,
               26,20,24,24,19,27,15,28,8,28,6,29,3,28,2,26), LIGHT, INK)
    d.line((6,21,7,18,10,15,14,13,18,13), PAPER, 2)
    d.point([(7,23),(11,17),(15,15),(24,12)], PAPER)
    d.point([(17,25),(19,24),(22,23),(20,22),(23,21),(24,19),(15,26),(13,26)], DYE)
    d.line((21,25,24,22), INK)
    glint(d, 3, 12, LIGHT)


def teapot(d):
    d.ellipse((20,11,31,24), LIGHT, INK)
    d.ellipse((22,13,29,21), PAPER, INK)
    d.polygon((11,18,7,16,5,11,0,11,2,14,4,21,11,25), DYE, INK)
    d.line((2,12,4,12), LIGHT)
    d.ellipse((7,10,25,27), DYE, INK)
    d.rounded_rectangle((10,26,22,28), 1, LIGHT, INK)
    d.ellipse((10,8,22,13), LIGHT, INK)
    d.ellipse((14,5,18,9), LIGHT, INK)
    d.line((10,12,22,12), INK)
    d.line((10,15,9,17,9,19), PAPER)
    d.line((12,25,20,25), LIGHT)
    glint(d, 16, 19)
    d.point([(13,19),(19,19),(16,19)], PAPER)
    d.line((6,8,4,6,6,4,5,2), DYE)
    d.line((10,7,8,5,10,3), DYE)


def cup(d):
    for x in (2,18):
        d.ellipse((x,7,x+11,18), LIGHT, INK)
        d.ellipse((x+2,9,x+9,15), PAPER, INK)
    d.rounded_rectangle((7,26,24,29), 1, DYE, INK)
    d.polygon((14,18,17,18,17,23,22,26,9,26,14,23), LIGHT, INK)
    d.polygon((7,6,24,6,23,13,21,17,17,20,14,20,10,17,8,13), LIGHT, INK)
    d.polygon((22,7,23,7,22,13,20,17,16,19,13,18,18,16,21,12), DYE)
    d.line((9,8,10,13,11,14), PAPER, 2)
    d.rounded_rectangle((6,4,25,7), 1, LIGHT, INK)
    d.line((14,21,14,23), INK)
    d.line((17,21,17,23), INK)
    d.line((14,21,17,21), INK)
    d.line((8,5,13,5), PAPER)
    d.line((12,27,19,27), LIGHT)
    glint(d, 3, 4)
    glint(d, 27, 21)


def trolley(d):
    d.line((3,1,27,1), INK)
    d.line((15,1,11,4,15,6,20,4,15,1), INK)
    d.line((3,30,12,23,19,23,28,30), INK, 2)
    d.rounded_rectangle((6,8,25,26), 3, DYE, INK)
    d.rounded_rectangle((5,6,26,10), 2, LIGHT, INK)
    d.rectangle((11,6,20,10), PAPER, INK)
    d.line((13,8,18,8), DYE)
    for x in (7,16):
        d.rectangle((x,11,x+8,18), PAPER, INK)
        d.line((x+1,17,x+6,12), LIGHT)
        d.line((x+4,17,x+7,14), LIGHT)
        d.ellipse((x+1,20,x+4,23), LIGHT, INK)
    d.line((7,19,24,19), LIGHT)
    d.line((8,25,23,25), LIGHT)
    d.rectangle((13,23,18,27), DYE, INK)


def cap(d):
    d.polygon((6,13,25,13,25,22,21,22,16,26,10,23,6,22), DYE, INK)
    d.polygon((6,14,24,14,16,20,9,17,9,22,6,22), INK)
    d.polygon((1,11,16,4,30,11,16,18), DYE, INK)
    d.line((6,11,15,6), PAPER)
    d.line((15,11,23,12,27,15,27,24), INK, 3)
    d.line((15,11,23,12,27,15,27,24), LIGHT)
    d.ellipse((14,9,18,12), LIGHT, INK)
    d.polygon((27,20,29,22,30,27,25,27,25,23), LIGHT, INK)
    d.point((27,22), PAPER)
    glint(d, 4, 21)


def recipes(d):
    d.rounded_rectangle((5,3,26,28), 2, DYE, INK)
    d.rounded_rectangle((6,22,25,27), 2, PAPER, INK)
    d.line((10,25,24,25), LIGHT)
    d.polygon((18,23,22,23,22,30,20,28,18,30), LIGHT, INK)
    d.rounded_rectangle((5,3,26,23), 2, DYE, INK)
    d.line((8,4,8,22), LIGHT)
    d.line((10,4,10,22), INK)
    for y in (6,19):
        d.line((6,y,9,y), LIGHT, 2)
        d.line((13,y,23,y), LIGHT)
    # The chef's toque, inlaid into the cover.
    for x,y in ((12,9), (19,9), (15,7)):
        d.ellipse((x,y,x+5,y+5), PAPER)
    d.rectangle((15,12,21,17), PAPER)
    d.line((16,12,16,14), LIGHT)
    d.line((19,12,19,14), LIGHT)
    d.line((15,15,21,15), DYE)


def compass(d):
    d.ellipse((4,4,26,26), DYE, INK)
    d.ellipse((6,6,24,24), PAPER, INK)
    for dx, dy in ((1,1),(-1,1),(-1,-1),(1,-1)):
        d.polygon((15+dx*9,15+dy*9,15+dx*4,15,15,15+dy*4), LIGHT, INK)
    for dx, dy in ((1,0),(-1,0),(0,-1),(0,1)):
        tip = (15+dx*14, 15+dy*14)
        a = (15+dx*3-dy*3, 15+dy*3+dx*3)
        b = (15+dx*3+dy*3, 15+dy*3-dx*3)
        d.polygon([tip,a,(15,15),b], PAPER, INK)
        d.polygon([tip,a,(15,15)], LIGHT if dy==-1 else DYE, INK)
    d.ellipse((13,13,17,17), LIGHT, INK)
    d.point((15,15), PAPER)


def build():
    plates = []
    for draw in (spritz, samples, crest, survey, pipe, lemon, teapot, cup, trolley,
                 cap, recipes, compass):
        im = Image.new("L", (32, 32), PAPER)
        draw(ImageDraw.Draw(im))
        plates.append([[im.getpixel((x, y)) for x in range(32)] for y in range(32)])
    return plates
