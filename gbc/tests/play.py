"""Play the real cartridge through PyBoy inputs, with an isolated save file.

The .noi file lets tests read progress without patching the running game.
--all plays every order. The short run covers a case from each book.
"""
from pathlib import Path
import json
import re
import shutil
import sys
import tempfile

from pyboy import PyBoy

rom = Path(sys.argv[1]).resolve()
folder = rom.parent
address = int(re.search(r'DEF _game (0x[0-9A-F]+)',rom.with_suffix('.noi').read_text())[1],16)
shots = folder/'frames'
shots.mkdir(exist_ok=True)
full = '--all' in sys.argv
session = tempfile.TemporaryDirectory(dir=folder)
copy = Path(session.name)/rom.name
shutil.copyfile(rom,copy)


def boot():
    global gb
    gb = PyBoy(str(copy), window='null',sound_emulated=False)
    gb.set_emulation_speed(0)
    gb.tick(160,True)


def state():
    return gb.memory[address:address+70]


def frame(label):
    image=gb.screen.image.copy()
    assert image.size==(160,144) and len(image.getcolors())>=3
    image.save(shots/(label+'.png'))


def press(inputs):
    for step in inputs.split():
        if step.isdigit():
            gb.tick(int(step),True)
            continue
        button,*times = step.split(':')
        gb.button(button,delay=int(times[0]) if times else 3)
        gb.tick(int(times[1]) if len(times)>1 else 24,True)


def check(stage,room):
    s=state()
    if (s[3],s[0])!=(stage,room):
        frame('failure')
        raise AssertionError((stage,room,s[:10]))


def play_story():
    frame('title')
    press('start a')
    frame('bridge')
    check(0,7)
    # Walk onto the central island and back. Hold B to run with the D-pad.
    gb.button_press('b')
    press('up:62:83')
    gb.button_release('b')
    gb.tick(12,True)
    check(0,4)
    frame('court')
    press('select a down:24:40 left:10')
    check(0,7)
    press('a a select a')
    check(1,6)
    frame('stall')
    press('left:34:50 up:11 a')
    frame('leo')
    press('a a select a right:10 up:12 a')
    check(2,7)
    frame('samples')
    # Pick the cloudier sample, read the hint, then correct the answer.
    press('a down a a a down a a select a left:43:60 up:11')
    check(3,3)
    press('a a down a right right')
    frame('compass')
    press('a a a select a up:10')
    check(4,1)
    press('a a down a select a left:41:55 up:10')
    check(5,5)
    press('a a down a a select a')
    check(6,5)
    frame('garden')
    press('down:26:40 right:34:50 a a down a select a right:10 up:10')
    check(7,2)
    press('a a down a select a right:27:40 up:10')
    check(8,8)
    press('a down a a 42')
    frame('pour')
    press('a a a select a left:34:50 up:11 a')
    check(10,6)
    frame('award')
    press('a a start')
    frame('journal')
    press('b')
    print('Story complete, final choice saved',flush=True)


def resume():
    before=state()
    gb.stop(save=True)
    boot()
    press('start')
    frame('continue')
    press('a')
    assert state()==before, (before,state())
    print('Cold boot and cartridge save restored',flush=True)


def interrupted_save():
    # Produce two distinct journals, then simulate losing the commit marker
    # on the last write. Only the temporary PyBoy battery file is modified.
    press('start b')
    previous = state()
    press('start up a b')
    assert state()[6] != previous[6]
    gb.stop(save=True)
    battery = copy.with_suffix('.gbc.ram')
    data = bytearray(battery.read_bytes())
    stride = 3 + len(previous) + 2  # marker, revision, serial, game, checksum
    assert data[0] == data[stride] == 0xac
    newest = stride if (data[stride+2]-data[2])%256 == 1 else 0
    data[newest] = 0
    battery.write_bytes(data)
    boot()
    press('start a')
    assert state() == previous
    print('Previous journal recovered after an interrupted save', flush=True)


def ride(room):
    here=state()[0]
    press('select')
    if room%3!=here%3:
        press('right' if (room-here)%3==1 else 'left')
    if room//3!=here//3:
        press('down' if (room//3-here//3)%3==1 else 'up')
    press('a')
    check(10,room)


def choose(pos):
    press(['a','down a','up a'][pos])


walks={
    'SOURCE':'left:18:32 up:10', 'CASK':'right:26:40 up:10',
    'STEEP':'up:10 right:34:50', 'ENERGY':'left:26:40 up:10',
    'CULTURE':'left:26:40 down', 'LEMON':'down:26:40 right:34:50',
    'LAB':'right:10 up:10', 'TERRACE':'right:27:40 up:10',
    'INES':'right:10 up:10', 'LEO':'left:34:50 up:11'
}


courses = json.loads((folder/'tours.json').read_text())
cartridge = rom.read_bytes()


def workshop():
    # Read just the five illustration rows from the actual CGB tile buffer.
    return b''.join(bytes(gb.memory[0,0x8bf0+i*320:0x8bf0+i*320+224]) for i in range(5))


def text_tiles():
    return bytes(gb.memory[0,0x9200:0x9800])+bytes(gb.memory[1,0x8800:0x8a00])


def journal_walk():
    before=state()
    press('start down down a')
    frame('tours')
    press('a a')
    frame('controls')
    press('355')
    frame('spring')
    # Automatic start, animation, pause, replay and station jumps.
    phases=set()
    for _ in range(10):
        phases.add(workshop())
        gb.tick(8,True)
    assert len(phases)==4
    press('start')
    held=gb.screen.image.tobytes()
    gb.tick(800,True)
    assert gb.screen.image.tobytes()==held
    press('a left')
    assert gb.screen.image.tobytes()==held
    press('down')
    second=workshop()
    assert second not in phases
    press('a')
    page=text_tiles()
    press('select')
    frame('batch')
    assert page!=text_tiles()
    press('select')
    assert page==text_tiles()
    press('b b')
    assert state()==before
    resume()
    press('start down down a a a')
    frame('bookmark')
    press('a a')
    assert workshop()==second and page==text_tiles()
    press('up')
    assert workshop() in phases
    press('b b')
    assert state()==before
    print('Journal tour, animation, pause, batch, rewind and saved caption passed',flush=True)


def academies():
    assert len(courses)==15
    stops_seen=0
    for guild,(room,npc) in enumerate([(0,'SOURCE'),(3,'CASK'),(5,'STEEP'),(2,'ENERGY'),(8,'CULTURE')]):
        ride(room)
        press(walks[npc])
        for i in range(3):
            n=guild*3+i
            press('a')
            if n==0: frame('source')
            choose(i)
            if n==0: press('down a')  # Restart the bookmarked tour.
            press('a')
            tour=courses[n]
            art_ids=[int(a) for a in re.findall(r',\d+,(\d+),\{', (folder/f'walk{21+n}.c').read_text())]
            assert len(art_ids)==len(tour['stops'])
            for station,art in zip(tour['stops'],art_ids):
                start=(36+art//3)*16384+art%3*4480
                frames={cartridge[o:o+1120] for o in range(start,start+4480,1120)}
                assert len(frames)==4
                assert workshop() in frames,(tour['id'],station['stop'])
                frame(tour['id']+'-'+station['stop'])
                stops_seen+=1
                if n==1 and stops_seen==9: frame('juice')
                if full or n==7:
                    for j,panel in enumerate(station['panels']):
                        assert workshop() in frames,(n,station['stop'],j)
                        if panel['title'] and j and not station['panels'][j-1]['title']:
                            frame(tour['id']+'-'+station['stop']+'-gear')
                        previous=text_tiles()
                        if n==7:
                            # The entire Tea course plays without any input.
                            for _ in range(55):
                                gb.tick(20,False)
                                if previous!=text_tiles(): break
                            gb.tick(20,True)
                        else:
                            press('a')
                        assert previous!=text_tiles(),(n,station['stop'],j)
                else:
                    press('down')
            press('a')
            if n==0:
                choose(0)
                assert not state()[7]
                press('a')
            choose((n+1)%3)
            press('a')
            assert state()[7]+256*state()[8]==(2<<n)-1, (n,state()[:10])
            if n==14: frame('graduate')
            press('a')
            print('Passed',tour['name'],flush=True)
    print(stops_seen,'production stops and all 15 stamps passed',flush=True)


def cases():
    clues=re.findall(r'^\{([A-Z]+),',(folder/'clues.h').read_text(),re.M)
    orders=re.findall(r',\d+,\{([0-9,]+)\}\}',(folder/'orders.h').read_text())
    assert len(orders)==60
    for i in (range(60) if full else (30,0)):
        press('start down down down a')
        if i<30: press('select')
        press('down '*(i%30//5)+'right '*(i%5)+'a a')
        assert state()[9]==i, (i,state()[:10])
        items=[clues[int(idx)] for idx in orders[i].split(',')]
        for n,place in enumerate(items+['LEO']):
            press('select a '+walks[place]+' a')
            if i==30 and n==0: frame('clue')
            if place=='LEO': press('a')
            choose((i+2*n+1)%3)
            if place!='LEO':
                assert state()[10+i]==n+1, (i,place,n,state())
                press('b')
                if i==30 and n==0: resume()
            else:
                assert state()[10+i]==255 and state()[9]==255,(i,n,state())
                if i==30: frame('recipe')
                press('a a a a')
                if full and i==59: press('a')
        print('Solved',i+1,flush=True)


boot()
try:
    play_story()
    resume()
    journal_walk()
    academies()
    cases()
    resume()
    interrupted_save()
    print('Cartridge regression passed')
except Exception:
    gb.screen.image.save(shots/'failure.png')
    raise
finally:
    gb.stop(save=False)
    session.cleanup()
