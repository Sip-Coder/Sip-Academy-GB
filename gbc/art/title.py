"""Sip Academy title plate. Coordinates are screen pixels on a CGB panel."""

from PIL import Image, ImageDraw

# The neighboring families share colors so that the tile boundaries disappear.
INK, TEAL, GOLD, IVORY, NAVY, INDIGO, ROSE, CORAL, SUN, AQUA = range(10)
COLORS = (
    '101c35', '1d485c', 'f69848', 'fff6cd', '29345e',
    '535084', 'b86c91', 'f39170', 'ffd480', '65c0bf',
)
FAMILIES = [
    (INK, TEAL, GOLD, IVORY),         # lettering
    (INK, TEAL, INDIGO, ROSE),        # dusk
    (INDIGO, ROSE, CORAL, SUN),       # clouds
    (ROSE, CORAL, SUN, IVORY),        # sun
    (INK, NAVY, INDIGO, ROSE),        # mountains
    (INK, INDIGO, ROSE, SUN),         # backlit buildings
    (INK, TEAL, AQUA, IVORY),         # waterfall
    (INK, TEAL, CORAL, SUN),          # reflections
]


def star(d, x, y, r=2):
    for i in range(1, r + 1):
        color = GOLD if i < r else TEAL
        d.point([(x - i, y), (x + i, y), (x, y - i), (x, y + i)], color)
    d.point((x, y), IVORY)


def wordmark(im, d):
    # Typeset the masthead with hand-shaped glyphs. Each letter has its own
    # contours, including ink traps, serifs and cutouts.
    mask = Image.new('1', im.size)
    pen = ImageDraw.Draw(mask)

    def glyph(x, y, outline, hole=()):
        pen.polygon([(x + u, y + v) for u, v in outline], 1)
        if hole:
            pen.polygon([(x + u, y + v) for u, v in hole], 0)

    glyph(55, 3, [(11, 4), (9, 2), (5, 1), (3, 3), (4, 4), (10, 6),
                  (12, 8), (12, 10), (9, 13), (4, 13), (1, 12), (0, 13), (0, 8),
                  (3, 11), (7, 12), (9, 10), (8, 9), (2, 7), (0, 5), (0, 3),
                  (3, 0), (8, 0), (10, 1), (11, 0)])
    glyph(74, 3, [(0, 0), (9, 0), (6, 2), (6, 11), (9, 13), (0, 13), (3, 11), (3, 2)])
    glyph(90, 3, [(0, 0), (10, 0), (13, 2), (13, 5), (10, 8), (6, 8),
                  (6, 11), (9, 13), (0, 13), (2, 11), (2, 2)],
          [(6, 1), (8, 1), (9, 2), (9, 5), (8, 6), (6, 6)])
    for x, y in ((7, 20), (47, 20)):
        glyph(x, y, [(0, 19), (3, 17), (10, 0), (12, 0), (19, 17), (21, 19),
                     (11, 19), (14, 17), (13, 14), (7, 14), (6, 17), (8, 19)],
              [(8, 11), (10, 6), (12, 11)])
    glyph(30, 20, [(15, 6), (12, 3), (9, 2), (7, 2), (5, 5), (4, 9), (5, 14),
                   (8, 17), (11, 17), (15, 14), (15, 16), (12, 19), (6, 19),
                   (2, 16), (0, 12), (0, 7), (2, 3), (6, 0), (11, 0), (14, 1), (15, 0)])
    glyph(70, 20, [(0, 0), (10, 0), (15, 2), (18, 7), (18, 12), (15, 17),
                   (10, 19), (0, 19), (2, 17), (2, 2)],
          [(7, 2), (9, 2), (12, 4), (13, 7), (13, 12), (12, 15), (9, 17), (7, 17)])
    glyph(91, 20, [(0, 0), (15, 0), (16, 5), (12, 2), (6, 2), (6, 8),
                   (10, 8), (12, 6), (12, 12), (10, 10), (6, 10), (6, 17),
                   (12, 17), (16, 14), (15, 19), (0, 19), (2, 17), (2, 2)])
    glyph(110, 20, [(0, 0), (7, 0), (11, 11), (16, 0), (22, 0), (20, 2),
                    (20, 17), (22, 19), (13, 19), (15, 17), (15, 8), (10, 19),
                    (9, 19), (4, 6), (4, 17), (6, 19), (0, 19), (2, 17), (2, 2)])
    glyph(134, 20, [(0, 0), (9, 0), (7, 2), (11, 9), (15, 2), (13, 0),
                    (20, 0), (18, 2), (12, 12), (12, 17), (15, 19),
                    (4, 19), (7, 17), (7, 12), (2, 2)])

    # Chiselled golden faces with deep blue raised baselines.
    for offset, color in [(3, INK), (2, TEAL), (1, TEAL)]:
        im.paste(color, (0, offset, 160, 144 + offset), mask)
    for x in range(6, 155):
        for y in range(3, 40):
            if mask.getpixel((x, y)):
                highlight = (y < 9 or 20 <= y < 29 or y in (12, 34, 35)
                             or not mask.getpixel((x - 1, y)))
                d.point((x, y), IVORY if highlight else GOLD)

    for right in (False, True):
        def mirrored(*xy):
            return [(159 - x if right else x, y) for x, y in xy]

        d.line(mirrored((7, 10), (44, 10)), TEAL)
        d.line(mirrored((16, 10), (36, 10)), GOLD)
        for k in range(3):
            x = 21 + k * 6
            d.polygon(mirrored((x, 5), (x + 3, 6), (x + 5, 9), (x + 1, 8)), GOLD)
            d.polygon(mirrored((x, 15), (x + 2, 12), (x + 5, 11), (x + 3, 14)), TEAL)
            d.point(mirrored((x, 5), (x + 3, 12)), IVORY)
        sx = 114 if right else 45
        star(d, sx, 10, 5)
        star(d, 147 if right else 12, 10, 3)
        for x, y in [(4, 4), (18, 17), (33, 2), (50, 5), (39, 15), (4, 30), (22, 18)]:
            d.point(mirrored((x, y)), GOLD if x % 2 else TEAL)


def subtitle(d):
    # Four-by-six illuminated caption.
    glyphs = {
        'A': '699F99', 'C': '788887', 'D': 'E9999E', 'E': 'F8E88F',
        'H': '99F999', 'L': '88888F', 'N': '9DDBB9', 'O': '699996',
        'R': 'E99EA9', 'T': 'E44444', 'U': '999996', 'Y': 'AA4444',
    }
    x = 37
    for ch in 'THE CLOUDY CURRENT':
        if ch == ' ':
            x += 4
            continue
        for j, row in enumerate(glyphs[ch]):
            for i in range(4):
                if int(row, 16) & (8 >> i):
                    d.point((x + i, j + 46), IVORY)
        x += 5
    for x in (30, 128):
        d.line((x - 2, 48, x + 2, 48), GOLD)
        d.line((x, 46, x, 50), GOLD)
        d.point((x, 48), IVORY)
    d.line((10, 48, 25, 48), TEAL)
    d.line((133, 48, 149, 48), TEAL)


def landscape(d):
    """Compass Court, the falls and the Globe Library at sunset."""
    d.rectangle((0, 56, 159, 96), ROSE)
    d.rectangle((43, 66, 114, 83), CORAL)
    d.rectangle((48, 73, 95, 81), SUN)
    d.ellipse((57, 64, 71, 78), IVORY)
    for x, y, w, color in [(38, 66, 12, ROSE), (77, 65, 7, CORAL), (51, 71, 9, SUN),
                           (60, 72, 3, SUN), (69, 70, 19, SUN), (76, 69, 8, SUN),
                           (82, 67, 16, SUN), (39, 69, 9, SUN), (50, 63, 25, CORAL),
                           (53, 64, 5, CORAL), (69, 62, 14, CORAL), (92, 63, 7, CORAL)]:
        d.line((x, y, x + w, y), color)

    # Angular alpine ridges, lit only along the face nearest the sun.
    def range_of_peaks(points, color, light):
        d.polygon(points + [(points[-1][0], 95), (points[0][0], 95)], color)
        for (x, y), (u, v) in zip(points, points[1:]):
            if (x < 64 and y < v) or (x >= 64 and y > v):
                if x >= 64:
                    x, y, u, v = u, v, x, y
                d.polygon([(x, y), (u, v), (x, v + 1), (x + (u - x) // 3, v - 1)], light)

    range_of_peaks([(0, 74), (42, 68), (47, 72), (51, 70), (54, 74), (57, 73),
                    (63, 79), (69, 75), (73, 75), (77, 71), (83, 74), (95, 66), (159, 68)],
                   ROSE, CORAL)
    range_of_peaks([(0, 59), (15, 64), (22, 70), (29, 63), (34, 66), (38, 58),
                    (43, 66), (50, 73), (54, 72), (60, 78), (67, 81), (77, 74),
                    (81, 75), (90, 64), (95, 67), (101, 62), (107, 71), (120, 60),
                    (128, 67), (138, 57), (143, 64), (146, 62), (159, 70)],
                   INDIGO, ROSE)
    range_of_peaks([(0, 56), (5, 56), (15, 70), (20, 66), (29, 72), (36, 68),
                    (47, 78), (57, 79), (65, 83), (75, 80), (93, 76), (110, 69),
                    (129, 74), (148, 63), (155, 56), (159, 56)], NAVY, INDIGO)

    def pine(x, y, h, color):
        for i in (1, 2, 3):
            w = max(1, h * i // 12)
            tip = y - h + h * (i - 1) // 4
            base = y - h * (3 - i) // 4
            d.polygon([(x, tip), (x - w, base), (x + w, base)], color)

    # High viaduct trailing into the valley.
    for x in range(40, 84, 6):
        d.line((x, 81, x, 89), INDIGO, 2)
        d.line((x - 2, 82, x + 2, 82), INDIGO)
    d.rectangle((39, 80, 84, 81), INDIGO)
    d.line((41, 79, 78, 79), ROSE)
    d.line([(44, 65), (46, 65), (47, 66), (48, 65), (49, 65)], INDIGO)
    d.line([(50, 62), (52, 63), (54, 62)], INDIGO)
    d.rectangle((0, 88, 159, 103), INK)
    for x in range(0, 160, 2):
        h = 4 + ((x * 17 + x * x) % 7)
        if 47 < x < 75:
            h = 1 + h // 3
        pine(x, 88, h, INK)

    # Left-hand cliffs and waterfall.
    d.polygon([(0, 70), (24, 72), (24, 75), (37, 75), (37, 81), (46, 85),
               (46, 92), (58, 99), (0, 108)], INK)
    d.polygon([(20, 76), (37, 76), (37, 87), (44, 87), (45, 95), (51, 99),
               (51, 103), (27, 103)], TEAL)
    for x, y, w, h in [(25, 77, 9, 10), (25, 90, 12, 10)]:
        d.rectangle((x, y, x + w, y + h), AQUA)
        d.line((x, y, x + w, y), IVORY)
        for i in range(0, w + 1, 2):
            d.line((x + i, y, x + i, y + 1 + (3 * i + 4) % (h - 1)), IVORY)
        d.line((x - 3, y + h + 1, x + w + 2, y + h + 1), IVORY)
        d.point([(x, y + h - 1), (x + w - 1, y + h), (x + w + 2, y + h - 1)], IVORY)
    for x, h in [(6, 21), (15, 17), (21, 11), (36, 8), (41, 6)]:
        pine(x, 77, h, INK)
    for x, h in [(4, 29), (14, 20), (22, 17), (25, 11), (48, 12), (52, 7)]:
        pine(x, 101, h, INK)

    # Window light under a series of stepped, bronze rooflines.
    def windows(x, y, count, step=4, height=3):
        for i in range(count):
            u = x + i * step
            d.line((u, y, u, y + height - 1), SUN)
            if (i + y) % 3:
                d.line((u + 1, y + 1, u + 1, y + height - 1), ROSE)

    d.rectangle((123, 80, 159, 102), INK)
    d.polygon([(121, 81), (135, 69), (150, 81)], INK)
    d.line([(121, 81), (135, 69), (150, 81)], ROSE)
    windows(129, 82, 5)
    windows(129, 88, 4)
    d.line((124, 93, 150, 93), INDIGO)

    d.line((126, 94, 142, 94), ROSE)
    windows(133, 76, 2, 3, 3)

    # Three arches and the Campus Loop trolley.
    for x in range(43, 77, 11):
        d.line((x - 1, 90, x - 1, 101), INK, 3)
        d.line((x, 91, x, 101), INDIGO)
        d.line((x - 2, 95, x + 1, 95), ROSE)
        d.line((x - 3, 100, x + 1, 100), INDIGO)
        if x < 76:
            d.arc((x, 92, x + 9, 105), 180, 360, INDIGO, 2)
            d.arc((x, 92, x + 9, 105), 182, 315, ROSE)
    d.rectangle((41, 90, 78, 91), INK)
    d.line((41, 90, 78, 90), ROSE)
    d.line((42, 91, 42, 99), ROSE)
    d.rectangle((44, 84, 66, 89), INK)
    d.line((45, 83, 51, 83), INK)
    d.line((54, 83, 60, 83), INK)
    d.line((45, 84, 65, 84), ROSE)
    d.line((45, 89, 65, 89), INDIGO)
    for x in range(46, 66, 3):
        d.rectangle((x, 86, x + 1, 87), SUN)

    # Clock tower.
    d.rectangle((111, 70, 125, 101), INK)
    d.line((111, 71, 111, 92), ROSE)
    d.line((113, 72, 113, 89), INDIGO)
    d.polygon([(109, 70), (114, 64), (118, 54), (122, 64), (127, 70)], INK)
    d.line([(110, 69), (114, 64), (117, 57)], SUN)
    d.line([(117, 58), (116, 66), (114, 69)], INDIGO)
    d.line((110, 70, 126, 70), ROSE)
    d.line((111, 72, 124, 72), INDIGO)
    d.ellipse((114, 74, 122, 82), SUN)
    d.line([(118, 75), (118, 78), (120, 79)], INK)
    d.line((111, 84, 126, 84), INDIGO)
    windows(115, 86, 3, 3, 4)

    # The library dome with brass ribs and an armillary on the roof.
    d.ellipse((79, 77, 109, 98), INK)
    d.line((94, 76, 94, 86), SUN)
    for w in (6, 11, 15):
        d.arc((94 - w, 77, 94 + w, 96), 181, 355, ROSE)
    d.point([(84, 81), (89, 79), (90, 78), (98, 78), (103, 81)], SUN)
    d.line((77, 86, 111, 86), SUN)
    d.rectangle((79, 87, 109, 102), INK)
    d.line((79, 88, 109, 88), ROSE)
    d.line((79, 96, 109, 96), INDIGO)
    windows(81, 90, 7, 4, 5)
    windows(81, 98, 7, 4, 2)
    d.ellipse((89, 65, 99, 75), INK, SUN)
    d.ellipse((92, 65, 96, 75), outline=ROSE)
    d.line((88, 72, 100, 68), SUN)
    d.line((94, 75, 94, 77), SUN)
    d.point((94, 63), SUN)

    for x, h in [(75, 11), (78, 9), (108, 9), (113, 12), (124, 10),
                 (129, 13), (137, 11), (140, 14), (144, 17), (153, 29), (159, 22)]:
        pine(x, 101, h, INK)
    d.line((75, 93, 75, 100), INDIGO)
    d.line((75, 100, 140, 100), INDIGO)
    d.line((75, 101, 96, 101), ROSE)

    # Lake and sunset reflections.
    d.polygon([(23, 101), (51, 101), (55, 103), (118, 103), (136, 106),
               (146, 114), (125, 117), (45, 117), (14, 112)], TEAL)
    for x, y, w, color in [
            (101, 117, 29, INK),
            (61, 118, 7, TEAL), (72, 119, 5, TEAL), (82, 118, 3, TEAL),
            (18, 105, 23, AQUA), (37, 107, 13, AQUA), (32, 110, 8, AQUA),
            (27, 103, 16, AQUA), (31, 104, 8, IVORY), (39, 105, 6, IVORY),
            (16, 108, 6, AQUA), (44, 109, 4, AQUA), (38, 113, 5, AQUA),
            (58, 104, 21, CORAL), (64, 104, 9, SUN), (54, 106, 17, SUN),
            (74, 106, 9, CORAL), (60, 108, 21, CORAL), (65, 108, 8, SUN),
            (62, 109, 5, SUN), (56, 111, 14, CORAL), (57, 111, 4, SUN),
            (74, 111, 8, CORAL), (68, 113, 10, SUN), (55, 114, 5, CORAL),
            (59, 116, 16, CORAL), (63, 116, 6, SUN), (86, 110, 5, CORAL),
            (95, 108, 6, CORAL), (113, 112, 8, CORAL), (117, 109, 3, SUN),
            (116, 106, 6, SUN), (111, 104, 14, CORAL), (92, 106, 6, SUN)]:
        d.line((x, y, x + w, y), color)
    for x in (82, 87, 91, 94, 100, 103, 110, 121, 125):
        d.line((x, 103, x + 1, 103), SUN)
    for x, y, w in [(33, 111, 27), (46, 105, 13), (3, 109, 24), (20, 115, 38),
                    (79, 116, 43), (84, 112, 12), (99, 110, 13), (120, 108, 16),
                    (36, 117, 31), (63, 117, 34), (47, 113, 16)]:
        d.line((x, y, x + w, y), INK)

    # Foreground evergreens and a final compass flourish.
    for x, h in [(0, 39), (11, 22), (19, 18), (25, 14), (135, 15), (142, 24),
                 (148, 32), (155, 36), (159, 44)]:
        pine(x, 120, h, INK)
    # Reflected light on branches, with a few fireflies.
    for right in (False, True):
        def mirror(x):
            return 159 - x if right else x

        for x, y, h in [(12, 82, 25), (5, 72, 32), (20, 96, 17), (3, 106, 19)]:
            for k in range(4):
                tip = y + h * k // 5
                base = y + h * (k + 2) // 5
                w = max(1, h * (k + 1) // 16)
                d.polygon([(mirror(x), tip), (mirror(x + w + 2), base + 1),
                           (mirror(x - w), base + 2)], INK)
                d.polygon([(mirror(x), tip), (mirror(x + w), base),
                           (mirror(x + w - 1), base), (mirror(x), base - 2)], TEAL)
                d.line((mirror(x), base - 3, mirror(x - w // 2), base), TEAL)
                d.point((mirror(x + w), base), INK)

        # Copper lanterns on the river walk.
        x = mirror(10)
        d.rectangle((x - 4, 101, x + 4, 115), INK)
        d.line((x, 113, x, 124), TEAL)
        d.line((x - 1, 114, x - 1, 124), INK)
        d.line((x - 2, 115, x + 2, 115), TEAL)
        d.rectangle((x - 2, 108, x + 2, 112), GOLD)
        d.rectangle((x - 1, 108, x + 1, 111), IVORY)
        d.line((x - 4, 106, x + 4, 106), TEAL)
        d.line((x - 2, 105, x + 2, 105), TEAL)
        d.point((x, 103), GOLD)
        d.line((x - 2, 114, x + 2, 114), GOLD)
        for x, y in [(4, 102), (14, 113), (29, 115), (6, 121), (23, 139), (11, 133)]:
            if right:
                y += 2
            d.point((mirror(x), y), GOLD)
        d.line([(mirror(0), 143), (mirror(9), 138), (mirror(24), 136)], TEAL)
        for x, y in [(1, 143), (6, 140), (12, 138), (18, 137), (23, 137)]:
            if x < 22:
                d.polygon([(mirror(x), y), (mirror(x - 4), y - 7), (mirror(x - 1), y - 5)], TEAL)
            d.polygon([(mirror(x), y), (mirror(x + 7), y + 2), (mirror(x + 4), y + 3)], TEAL)
    d.polygon([(0, 56), (0, 72), (10, 66), (15, 67), (23, 61), (30, 60), (32, 58),
               (42, 58), (44, 56)], INK)
    d.polygon([(115, 56), (118, 57), (119, 59), (125, 59), (130, 61),
               (143, 61), (146, 64), (151, 65), (159, 70), (159, 56)], INK)
    for x, y, w in [(41, 56, 7), (62, 56, 14), (60, 57, 6), (75, 56, 32),
                    (83, 57, 14), (98, 56, 18), (49, 56, 6), (122, 59, 17),
                    (23, 62, 10), (11, 64, 5)]:
        d.line((x, y, x + w, y), INDIGO)
    d.point([(18, 64), (15, 58), (28, 57), (144, 57), (149, 62), (139, 60)], ROSE)
    d.line((117, 56, 117, 57), SUN)
    d.point((118, 55), IVORY)
    for x in (16, 143):
        star(d, x, 127, 4)
    d.line((42, 140, 117, 140), TEAL)
    d.line((58, 140, 101, 140), GOLD)
    for x in (70, 80, 90):
        d.rectangle((x - 3, 137, x + 3, 143), INK)
        star(d, x, 140, 3 if x == 80 else 2)


def pack(im):
    # Pack 2 bit shade values and a palette index for each 8x8 character.
    out = Image.new('P', im.size)
    out.putpalette(b''.join(bytes.fromhex(COLORS[c]) for p in FAMILIES for c in p))
    rgb = [bytes.fromhex(s) for s in COLORS]
    distances = [[sum((a - b)**2 for a, b in zip(u, v)) for v in rgb] for u in rgb]
    nearest = [[min(p, key=row.__getitem__) for row in distances] for p in FAMILIES]
    cost = [[distances[c][q] for c, q in enumerate(row)] for row in nearest]
    for y in range(0, 144, 8):
        for x in range(0, 160, 8):
            pixels = im.crop((x, y, x + 8, y + 8)).tobytes()
            colors = set(pixels)
            pal = next((i for i, family in enumerate(FAMILIES) if colors <= set(family)), None)
            if pal is None:
                # At a boundary choose the least expensive palette in RGB space.
                pal = min(range(8), key=lambda i: sum(cost[i][c] for c in pixels))
                pixels = [nearest[pal][c] for c in pixels]
            for j, c in enumerate(pixels):
                out.putpixel((x + j % 8, y + j // 8), pal * 4 + FAMILIES[pal].index(c))
    return out, [[COLORS[c] for c in p] for p in FAMILIES]


def build():
    im = Image.new('L', (160, 144), INK)
    d = ImageDraw.Draw(im)
    wordmark(im, d)
    subtitle(d)
    landscape(d)
    return pack(im)
