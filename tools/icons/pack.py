# Schneidet die gerenderten Bilder zu, schärft sie für kleine Größen und schreibt icons-art.js.
# Liegt in RENDER_ORDNER/masken ein gleichnamiges Bild, kommt es als Farbmaske dazu (Möbel).
# Aufruf: python3 tools/icons/pack.py RENDER_ORDNER [dazu]
# dazu: nur die Bilder im Ordner ergänzen oder ersetzen, alle übrigen in icons-art.js bleiben, wie sie sind
import base64, io, os, sys
from PIL import Image, ImageFilter

PX = 128
src = sys.argv[1]
dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'icons-art.js')
out, masks = [], []


def uri(im, **kw):
    b = io.BytesIO()
    im.save(b, 'WEBP', method=6, **kw)
    return f"data:image/webp;base64,{base64.b64encode(b.getvalue()).decode()}", len(b.getvalue())


for f in sorted(os.listdir(src)):
    if not f.endswith('.png'):
        continue
    im = Image.open(os.path.join(src, f)).convert('RGBA')
    box = im.getchannel('A').point(lambda a: 255 if a > 24 else 0).getbbox()
    if box is None:
        sys.exit(f'{f}: Bild ist leer')
    if box[0] == 0 or box[1] == 0 or box[2] == im.width or box[3] == im.height:
        sys.exit(f'{f}: Motiv ist am Bildrand abgeschnitten')
    im = im.crop(box)
    s = (PX - 6) / max(im.size)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    a = im.getchannel('A')
    im = im.convert('RGB').filter(ImageFilter.UnsharpMask(1.2, 70, 0))
    im.putalpha(a)
    c = Image.new('RGBA', (PX, PX))
    c.paste(im, ((PX - im.width) // 2, (PX - im.height) // 2))
    u, n = uri(c, quality=86)
    out.append(f" '{f[:-4]}':'{u}'")
    mp = os.path.join(src, 'masken', f)
    if os.path.exists(mp):
        k = Image.open(mp).convert('RGBA').crop(box).resize(im.size, Image.LANCZOS)
        m = Image.new('RGB', (PX, PX))
        m.paste(k.convert('RGB'), ((PX - im.width) // 2, (PX - im.height) // 2), k.getchannel('A'))
        u, l = uri(m, quality=70)
        masks.append(f" '{f[:-4]}':'{u}'")
        n += l
    print(f, n)
if 'dazu' in sys.argv[2:]:
    alt, teil = ([], []), 0
    for z in open(dst, encoding='utf8'):
        teil |= z.startswith('window.ICON_MASK')
        if z.startswith(" '"):
            alt[teil].append(z.rstrip().rstrip(','))
    name = lambda z: z.split("'")[1]
    out, masks = (sorted({**{name(z): z for z in a}, **{name(z): z for z in n}}.values(), key=name) for a, n in zip(alt, (out, masks)))
with open(dst, 'w', encoding='utf8') as h:
    h.write("'use strict';\n// Automatisch erzeugt von tools/icons/pack.py – nicht von Hand ändern.\n"
            "// In Blender gerenderte Icons (Modelle: tools/icons/render.py), eingebettet, damit das Spiel offline läuft.\n"
            'window.ICON_ART={\n' + ',\n'.join(out) + '\n};\n'
            '// Farbmasken der Möbel: rot = Hauptfarbe, grün = Akzentfarbe\n'
            'window.ICON_MASK={\n' + ',\n'.join(masks) + '\n};\n')
