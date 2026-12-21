"""Build 2bpp tiles, palette maps and collision data from the native artwork."""
from pathlib import Path
from itertools import chain
from collections import deque
import actors, world, title, font

out = Path('build')
def encode(colors, count=8):
    def rgb(c):
        return sum((int(c[i*2:i*2+2],16)>>3)<<(5*i) for i in range(3))
    assert len(colors)==count and all(len(p)==4 for p in colors)
    return list(map(rgb,chain(*colors)))

def emit(name,values,word=False):
    return ('const uint16_t ' if word else 'const uint8_t ')+name+'[]={\n'+''.join(
        ','.join(map(str,values[i:i+20]))+',\n' for i in range(0,len(values),20))+'};\n'

def tile(p):
    return [sum(((p[y*8+x]>>b)&1)<<(7-x) for x in range(8))
            for y in range(8) for b in (0,1)]

def padded(cells):
    # The PPU's tilemap stride is 32 even though only 20 columns are visible.
    return [cells[y*20+x] if x<20 else 0 for y in range(18) for x in range(32)]

def scene(n):
    if n==9:
        image,pal=title.build()
        collision=[]
    else:
        image,pal,walk=world.build(n)
        assert len(walk)==18 and all(len(r)==20 for r in walk)
        collision=[int(c=='#') for c in ''.join(walk)]
        points=world.spots(n)
        for x,y in points: collision[y*20+x]=1
        # Flood from the central path and ensure every exit and object is reachable.
        q=deque([(10,10)])
        seen=set()
        while q:
            x,y=q.popleft()
            if (x,y) in seen or not (0<=x<20 and 1<=y<18) or collision[y*20+x]: continue
            seen.add((x,y))
            q.extend([(x+1,y),(x-1,y),(x,y+1),(x,y-1)])
        for x,y in points:
            assert any(abs(x-a)+abs(y-b)==1 for a,b in seen),(n,x,y)
        for needed,xy in ((n>=3,(10,1)),(n<6,(10,17)),(n%3>0,(0,10)),(n%3<2,(19,10)),(n==7,(10,14))):
            assert not needed or xy in seen,(n,xy)
    tiles=[]; indices=[]; attrs=[]
    assert image.size==(160,144) and image.mode=='P'
    for y in range(0,144,8):
        for x in range(0,160,8):
            pixels=[image.getpixel((x+i,y+j)) for j in range(8) for i in range(8)]
            p=pixels[0]//4
            assert p<8 and all(c//4==p for c in pixels),(n,x,y,set(pixels))
            data=tile(pixels)
            if data not in tiles: tiles.append(data)
            i=tiles.index(data)
            # LCDC signed indexing, tile 0 lives at $9000. Use $8800..$97ff
            # on VBK0 then $8800..$8fff on VBK1. $9000 on VBK1 is the HUD.
            indices.append((i+128)%256)
            attrs.append(p+(8 if i>=256 else 0))
    assert len(tiles)<=384
    name=f'area{n}'
    print(name,len(tiles),'tiles')
    code=f'#pragma bank {10+n}\n#include <stdint.h>\n'
    code+=emit(name+'pal',encode(pal),True)+emit(name+'map',padded(indices))+emit(name+'attr',padded(attrs))
    code+=emit(name+'gfx',list(chain(*tiles)))
    if collision: code+=emit(name+'walls',collision)
    (out/(name+'.c')).write_text(code)
    return name,len(tiles)

areas=[scene(n) for n in range(10)]
with (out/'areas.h').open('w') as h:
    h.write('typedef struct {const uint16_t *pal; const uint8_t *map,*attr,*gfx,*walls; uint16_t size;} Area;\n')
    for a,_ in areas:
        h.write(f'extern const uint16_t {a}pal[]; extern const uint8_t {a}map[], {a}attr[], {a}gfx[], {a}walls[];\n')
    h.write('static const Area areas[]={\n')
    for a,size in areas:
        walls=a+'walls' if a!='area9' else '0'
        h.write(f'{{{a}pal,{a}map,{a}attr,{a}gfx,{walls},{size}}},\n')
    h.write('};\n')
    h.write('static const Spot spots[]={\n')
    for n in range(9):
        for x,y in world.spots(n): h.write(f'{{{n},{x},{y}}},')
        h.write('\n')
    h.write('};\n')

frames,pal,colors=actors.build()
assert len(frames)==len(colors)==18
obj=[]
for f in frames:
    assert len(f)==16 and all(len(r)==16 for r in f)
    for x in [0,8]:
        for y in [0,8]:
            obj+=tile([int(c) for row in f[y:y+8] for c in row[x:x+8]])
symbols=[
['00111100','01233210','01233210','01233210','01222210','01233210','00122100','00011000'],
['00010000','00121000','00131000','11232110','12333210','01121000','00121000','00010000'],
['00110000','00131000','00133100','00133310','00133310','00133100','00131000','00110000'],
['00011000','00133100','01333310','13333331','11133111','00133100','00133100','00011000'],
['00011000','00133100','01322310','13222231','13222231','01322310','00133100','00011000'],
['11111111','13111311','13311311','13131311','13113311','13111311','13111311','11111111'],
]
for symbol in symbols: obj+=tile(list(map(int,''.join(symbol))))+[0]*16
(out/'people.c').write_text('#pragma bank 8\n#include <stdint.h>\n'+emit('cast',obj)+emit('obj_pal',encode(pal),True)+
    emit('journal_map',padded([(i+128)%256 for i in range(360)])))
(out/'type.h').write_text(emit('typeface',list(chain(*(font.glyph(c) for c in range(32,128)))))+
    emit('actor_pal',list(colors)) + f'#define OBJ_TILES {len(obj)//16}\n')
import stamps
stickers=stamps.build()
assert len(stickers)==12
pixels=[]
for art in stickers:
    assert len(art)==32 and all(len(r)==32 for r in art)
    for x in range(0,32,8):
        for y in range(0,32,8):
            pixels+=tile([int(c) for row in art[y:y+8] for c in row[x:x+8]])
(out/'stickers.c').write_text('#pragma bank 9\n#include <stdint.h>\n'+emit('stickers',pixels)+
    emit('sticker_colors',encode(stamps.palettes(), 12),True))
