# Schneidet die gerenderten Bilder zu, schärft sie für kleine Größen und schreibt icons-art.js.
# Aufruf: python3 tools/icons/pack.py RENDER_ORDNER
import base64, io, os, sys
from PIL import Image, ImageFilter

PX = 128
src = sys.argv[1]
dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'icons-art.js')
out = []
for f in sorted(os.listdir(src)):
    if not f.endswith('.png'):
        continue
    im = Image.open(os.path.join(src, f)).convert('RGBA')
    box = im.getchannel('A').point(lambda a: 255 if a > 24 else 0).getbbox()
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
    b = io.BytesIO()
    c.save(b, 'WEBP', quality=86, method=6)
    out.append(f" {f[:-4]}:'data:image/webp;base64,{base64.b64encode(b.getvalue()).decode()}'")
    print(f, len(b.getvalue()))
with open(dst, 'w', encoding='utf8') as h:
    h.write("'use strict';\n// Automatisch erzeugt von tools/icons/pack.py – nicht von Hand ändern.\n"
            "// In Blender gerenderte Icons (Modelle: tools/icons/render.py), eingebettet, damit das Spiel offline läuft.\n"
            'window.ICON_ART={\n' + ',\n'.join(out) + '\n};\n')
