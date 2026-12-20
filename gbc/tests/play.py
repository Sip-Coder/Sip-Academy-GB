"""Play the real cartridge through PyBoy inputs, with an isolated save file.

The .noi file lets tests read progress without patching the running game.
--all plays every order. The short run covers a case from each book.
"""
from pathlib import Path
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


def academies():
    for guild,(room,npc) in enumerate([(0,'SOURCE'),(3,'CASK'),(5,'STEEP'),(2,'ENERGY'),(8,'CULTURE')]):
        ride(room)
        press(walks[npc])
        for i in range(3):
            n=guild*3+i
            press('a')
            if n==0: frame('source')
            choose(i)
            if n==1: frame('juice')
            press('a')
            choose((n+1)%3)
            press('a')
            assert state()[7]+256*state()[8]==(2<<(n))-1, (n,state()[:10])
            if n==14: frame('graduate')
            press('a')
    print('All 15 academy stamps earned',flush=True)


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
