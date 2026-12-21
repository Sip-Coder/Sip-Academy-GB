"""Build one bank per itinerary and up to three animated plates per art bank."""
from pathlib import Path
from json import loads, dumps
import tour_source, tour_leaf, tour_culture

out = Path('build')
tours = loads((out/'tours.json').read_text())
assert len(tours) == 15
animations = {}


def plate(stop, academy):
    artist = tour_source
    if stop.startswith('trade-'):
        artist = tour_culture
    elif stop.startswith('leaf-'):
        artist = tour_leaf
    frames = []
    for f in range(4):
        image, colors = artist.draw(stop, academy, f)
        assert image.size == (112, 40) and image.mode in ('P', 'L')
        assert image.getextrema() == (0, 3)
        if f == 0:
            palette = colors
        assert palette == colors and len(colors) == 4
        frames.append(image.tobytes())
    assert len(set(frames)) == 4, (stop, academy)
    # Color variants share tile data. The palette lives with the stage.
    index = animations.setdefault(tuple(frames), len(animations))
    rgb = [sum((int(c[i*2:i*2+2],16)>>3)<<(5*i) for i in range(3)) for c in palette]
    return index, '{'+','.join(map(str, rgb))+'}'


def caption(rows):
    assert len(rows) <= 6 and all(len(row) <= 23 for row in rows)
    return dumps('\n'.join(rows))


def bank(n, source):
    (out/f'walk{n}.c').write_text(f'#pragma bank {n}\n#include "tour.h"\n'+source)


def table(name, data):
    return 'static const '+name+'[]={\n'+',\n'.join(data)+'\n};\n'


index = ''
for n,tour in enumerate(tours):
    stops, pages = [], []
    for s in tour['stops']:
        art,palette = plate(s['stop'],tour['id'])
        before, after = s['input'], s['output']
        assert len(before) <= 2 and len(after) <= 2
        stops.append('{%s,%s,%s,%d,%d,%s}'%(dumps(s['place']), caption(before), caption(after), len(pages), art, palette))
        for p in s['panels']:
            assert len(p['title'])+len(p['body']) <= 6
            pages.append('{%s,%s,%d}'%(caption(p['title']),caption(p['body']),len(p['title'])))
    assert 0 < len(pages) < 255
    bank(21+n, table('Station stations',stops)+table('Caption captions',pages)+
         'const Course course%d={%s,stations,captions,%d,%d};\n'%(n,dumps(tour['name']),len(stops),len(pages)))
    index += f'extern const Course course{n};\n'
index += table('Course * const courses',[f'&course{i}' for i in range(len(tours))])
(out/'walk_index.h').write_text(index)


def tiles(frame):
    for y in range(0,40,8):
        for x in range(0,112,8):
            for j in range(y,y+8):
                offset = 112*j+x
                for bit in (0,1):
                    yield sum(((frame[offset+i]>>bit)&1)<<(7-i) for i in range(8))


assert len(animations) <= 84
plates = list(animations)
index = ''
for b in range(28):
    data = bytearray()
    for frames in plates[b*3:b*3+3]:
        for frame in frames:
            data.extend(tiles(frame))
    code = ''
    if data:
        index += f'extern const uint8_t plates{b}[];\n'
        code = f'const uint8_t plates{b}[]={{\n'
        code += ''.join(','.join(map(str,data[i:i+32]))+',\n' for i in range(0,len(data),32))
        code += '};\n'
    bank(36+b,code)
index += table('uint8_t * const plates',[f'plates{b}' for b in range((len(plates)+2)//3)])
(out/'plates.h').write_text(index)
print(len(plates),'animated workshop plates')
