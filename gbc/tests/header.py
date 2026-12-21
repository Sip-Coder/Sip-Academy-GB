"""Check the actual Game Boy Color header, mapper and both checksums."""
import hashlib
from pathlib import Path
import sys

rom = Path(sys.argv[1]).read_bytes()
assert rom[0x134:0x13e] == b'SIPACADEMY'
assert rom[0x143]==0xc0 and rom[0x147]==0x1b and rom[0x149]==2
assert len(rom)==32768<<rom[0x148]
assert (-sum(rom[0x134:0x14d])-25)&255==rom[0x14d]
assert (sum(rom[:0x14e])+sum(rom[0x150:]))&65535==int.from_bytes(rom[0x14e:0x150],'big')
assert rom[0x104:0x134].hex() == ('ceed6666cc0d000b03730083000c000d0008111f8889000e'
                                    'dccc6ee6ddddd999bbbb67636e0eecccdddc999fbbb9333e')
print(len(rom),'bytes, GBC only, MBC5 + 8 KiB RAM + battery, SHA-256',hashlib.sha256(rom).hexdigest())

# General DMA drops the bottom four bits of source addresses.
symbols = Path(sys.argv[1]).with_suffix('.noi')
if symbols.exists():
    address = {parts[1]:int(parts[2],16) for line in symbols.read_text().splitlines()
               if len(parts:=line.split())==3 and parts[0]=='DEF'}
    names = ['_cast','_stickers','_journal_map'] + [
        f'_area{i}{part}' for i in range(10) for part in ('map','attr','gfx')]
    names += [n for n in address if n.startswith('_plates')]
    for i in range(15):
        assert address['_course'+str(i)] >> 16 == 21+i
    for name in names:
        assert address[name]%16 == 0, name
    assert address['s__HEAP_END'] < 0xdd00, 'Preserve stack space'
