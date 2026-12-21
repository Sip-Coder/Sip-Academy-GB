"""Assemble the local player, installed web app, and single-file preview."""
import argparse
from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
GB = ROOT.parent / 'gbc'
WEB = ROOT / 'web'
VENDOR = ROOT / 'vendor'
OUT = ROOT / 'build'
WWW = OUT / 'www'
sys.path.insert(0, str(GB / 'art'))
import stamps


def icons():
    # Reuse the game's Sunset spritz and keep integer pixel edges.
    tile = Image.new('L', (32, 32))
    stamps.spritz(ImageDraw.Draw(tile))
    ImageDraw.floodfill(tile, (0, 0), 4)
    icon = Image.new('RGB', (48, 48))
    d = ImageDraw.Draw(icon)
    for y in range(48):
        d.line((0, y, 47, y), fill=(73-y, 49-y//3, 121-y))
    for x, y in [(36, 17), (9, 33), (32, 34), (21, 6)]:
        d.line((x-1, y, x+1, y), '#ffda85')
        d.line((x, y-2, x, y+2), '#ffda85')
    colors = ['#fff6d9', '#26152e', '#fa674b', '#ffc550']
    for y in range(32):
        for x in range(32):
            value = tile.getpixel((x, y))
            if value != 4:
                d.point((x+10, y+8), colors[value])
    for size in (180, 192, 512, 1024):
        icon.resize((size, size), Image.Resampling.NEAREST).save(WWW / f'icon-{size}.png')


def encoded(data):
    return b64encode(data).decode('ascii')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom', type=Path, default=GB / 'dist/SipAcademy.gbc')
    args = parser.parse_args()
    rom = args.rom.read_bytes()
    digest = sha256(rom).hexdigest()
    if args.rom.resolve() == (GB / 'dist/SipAcademy.gbc').resolve():
        expected = args.rom.with_suffix('.gbc.sha256').read_text().split()[0]
        if digest != expected:
            sys.exit('The packaged cartridge differs from its SHA-256 file.')
    subprocess.run([sys.executable, GB / 'tests/header.py', args.rom], check=True)
    WWW.mkdir(parents=True, exist_ok=True)
    icons()
    # Local script loading also works in offline WKWebView and file previews.
    wasm = (VENDOR / 'binjgb.wasm').read_bytes()
    payload = f"const cartridge = {{rom:'{encoded(rom)}', core:'{encoded(wasm)}', sha256:'{digest}'}};\n"
    scripts = [('binjgb.js', (VENDOR / 'binjgb.js').read_text()), ('cartridge.js', payload),
               ('player.js', (WEB / 'player.js').read_text())]
    styles = (WEB / 'console.css').read_text()
    page = (WEB / 'index.html').read_text()
    license_text = (VENDOR / 'binjgb-LICENSE.txt').read_text()
    page = page.replace('<!-- license -->', license_text)
    single = page.replace('<link rel="stylesheet" href="console.css">', '<style>'+styles+'</style>')
    single = '\n'.join(line for line in single.splitlines() if not line.strip().startswith('<link rel='))
    favicon = encoded((WWW / 'icon-192.png').read_bytes())
    single = single.replace('</head>', f'<link rel="icon" href="data:image/png;base64,{favicon}"></head>')
    files = {'index.html': page, 'console.css': styles, 'manifest.webmanifest':
             (WEB / 'manifest.webmanifest').read_text()}
    for name, script in scripts:
        files[name] = script
        single = single.replace(f'<script src="{name}"></script>', '<script>'+script+'</script>')
    for name, body in files.items():
        (WWW / name).write_text(body)
    (OUT / 'SipAcademy.html').write_text(single)
    assets = sorted([*files, *(p.name for p in WWW.glob('icon-*.png'))])
    sw = (WEB / 'sw.js').read_text()
    version = sha256(sw.encode())
    for name in assets:
        version.update(name.encode())
        version.update((WWW / name).read_bytes())
    (WWW / 'sw.js').write_text(sw.replace('__VERSION__', version.hexdigest()[:20])
                              .replace('__FILES__', json.dumps(assets)))
    print(f'Built {WWW} and {OUT / "SipAcademy.html"}')


if __name__ == '__main__':
    main()
