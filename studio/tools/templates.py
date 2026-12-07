#!/usr/bin/env python3
"""Templates ki list (+ preview banana).

  python3 studio/tools/templates.py                     # list
  python3 studio/tools/templates.py --previews <project> [src_id] # har template ka preview.jpg is project ke frame se + ALL-TEMPLATES.jpg
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import TEMPLATES, list_templates, proj_dir, dur, STUDIO, sources
from PIL import Image, ImageDraw, ImageFont

if len(sys.argv) > 2 and sys.argv[1] == '--previews':
    p = sys.argv[2]; d = proj_dir(p)
    vs = [s for s in sources(d) if not s.get('audio_only') and os.path.exists(s['file'])]
    sid = sys.argv[3] if len(sys.argv) > 3 else vs[0]['id']
    at = float(sys.argv[4]) if len(sys.argv) > 4 else dur(os.path.join(d, 'sources', sid + '.mp4')) * 0.4   # [src_id] [second]
    tiles = []
    for t in list_templates():
        r = subprocess.run([sys.executable, os.path.join(STUDIO, 'tools', 'build.py'), p, '--template', t, '--still', f'{at:.0f}', '--src', sid],
                           capture_output=True, text=True)
        still = os.path.join(d, 'out', 'STILL.jpg')
        if r.returncode or not os.path.exists(still):
            print('❌', t, r.stderr[-300:] or r.stdout[-300:]); continue
        im = Image.open(still).convert('RGB'); im.save(os.path.join(TEMPLATES, t, 'preview.jpg'), quality=85)
        tiles.append((t, im.resize((640, 360) if im.width > im.height else (203, 360)))); print('✅', t)
    cols = 3; rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * 640, rows * 400), (15, 15, 18)); dr = ImageDraw.Draw(sheet)
    for i, (t, im) in enumerate(tiles):
        x, y = i % cols * 640, i // cols * 400
        sheet.paste(im, (x + (640 - im.width) // 2, y + 40)); dr.text((x + 10, y + 10), t, fill='white')
    sheet.save(os.path.join(TEMPLATES, 'ALL-TEMPLATES.jpg'), quality=85)
    print('✅', os.path.join(TEMPLATES, 'ALL-TEMPLATES.jpg')); sys.exit()
for t in list_templates():
    j = json.load(open(os.path.join(TEMPLATES, t, 'template.json'), encoding='utf-8'))
    print(f'{t:28s} {j.get("name", "")}\n{"":28s} {j.get("about", "")}')
print(f'\nSab ek nazar mein: {os.path.join(TEMPLATES, "ALL-TEMPLATES.jpg")}')
