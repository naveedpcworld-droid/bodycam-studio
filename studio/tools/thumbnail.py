#!/usr/bin/env python3
"""Step 5 — thumbnail ke liye: case ke best frames (sab sources) + ChatGPT prompt + starred slang.

  python3 studio/tools/thumbnail.py <project>                          # out/thumb/frames_sheet.jpg + frame_XX.jpg + prompt.txt
  python3 studio/tools/thumbnail.py <project> --style mugshot --text "YOU'RE F*CKING DONE"
  python3 studio/tools/thumbnail.py <project> --at bodycam:123           # is source ke is second ka frame bhi

ChatGPT (student ka apna account) mein: prompt.txt paste + chuna hua frame upload (+ optional style ref).
Rules: 16:9, asli log (frame se), koi naam / shehar nahi, starred slang HAR thumbnail par. DNA: library/THUMBNAIL-DNA.md
"""
import argparse, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import proj_dir, load_json, dur, TEMPLATES, sources
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser(); ap.add_argument('project'); ap.add_argument('--at', action='append', default=[], help='src:second')
ap.add_argument('--text', help='thumbnail text (starred slang) — na do to transcript ki pehli gaali wali line')
ap.add_argument('--style', choices=['bodycam', 'arrow', 'mugshot', 'split', 'label', 'circle'], default='bodycam',
               help='thumbnail look — library/THUMBNAIL-DNA.md dekho')
a = ap.parse_args()
d = proj_dir(a.project); E = load_json(os.path.join(d, 'edit.json'))
SRC = {s['id']: s for s in sources(d) if os.path.exists(s['file']) and not s.get('audio_only')}
if not SRC:
    sys.exit('❌ koi video source nahi.')
first = next(iter(SRC))
td = os.path.join(d, 'out', 'thumb'); os.makedirs(td, exist_ok=True)
ts = []
for x in a.at:
    k, _, t = x.rpartition(':'); ts.append((k or first, float(t)))
hk = E.get('hook') or {}
if hk.get('e') and (hk.get('src') or first) in SRC:
    ts += [(hk.get('src') or first, hk['s'] + (hk['e'] - hk['s']) * f) for f in (0.25, 0.5, 0.75)]
ts += [(c.get('src') or first, c['at'] + 8) for c in E.get('chapters', []) if (c.get('src') or first) in SRC]
for k in SRC:
    L = dur(SRC[k]['file']); ts += [(k, L * f) for f in (0.15, 0.4, 0.65, 0.9)]
seen, uniq = set(), []
for k, t in ts:
    t = round(min(max(1, t), dur(SRC[k]['file']) - 1), 1)
    if (k, int(t / 5)) not in seen:
        seen.add((k, int(t / 5))); uniq.append((k, t))
paths = []
for i, (k, t) in enumerate(uniq[:16]):
    p = os.path.join(td, f'frame_{i + 1:02d}.jpg')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t}', '-i', SRC[k]['file'], '-frames:v', '1', '-q:v', '2', p], capture_output=True)
    if os.path.exists(p):
        paths.append((p, f'{k}:{t:.0f}'))
if not paths:
    sys.exit('❌ frames nahi nikle.')
cols = 4; W = 480; Hh = 270; rows = (len(paths) + cols - 1) // cols
sheet = Image.new('RGB', (cols * W, rows * Hh), 'black'); dr = ImageDraw.Draw(sheet)
for i, (p, t) in enumerate(paths):
    im = Image.open(p).convert('RGB').resize((W, Hh)); x, y = i % cols * W, i // cols * Hh
    sheet.paste(im, (x, y)); dr.rectangle([x, y, x + 150, y + 30], fill='black'); dr.text((x + 8, y + 6), f'#{i + 1} {t}', fill='yellow')
sheet.save(os.path.join(td, 'frames_sheet.jpg'), quality=88)

# ---- slang: transcript mein asli gaali wali lines (censored) — studio/docs/THUMBNAIL-DNA.md ----
import re
CENSOR = [(r'motherfuck\w*', lambda w: 'MOTHERF*CK' + w[10:].upper()), (r'fuck\w*', lambda w: 'F*' + w[2:].upper()),
          (r'bullshit\w*', lambda w: 'BULLSH*' + w[7:].upper()), (r'shit\w*', lambda w: 'SH*' + w[3:].upper()),
          (r'bitch\w*', lambda w: 'B*' + w[2:].upper()), (r'bastard\w*', lambda w: 'B*STARD' + w[7:].upper()),
          (r'asshole\w*', lambda w: 'A**HOLE' + w[7:].upper()), (r'goddamn\w*', lambda w: 'GODD*MN' + w[7:].upper()),
          (r'damn\w*', lambda w: 'D*MN' + w[4:].upper()), (r'dick\w*', lambda w: 'D*CK' + w[4:].upper()),
          (r'cocksucker', lambda w: 'C*CKSUCKER'), (r'crap\w*', lambda w: 'CR*P' + w[4:].upper()),
          (r'pissed|piss', lambda w: 'P*SS' + w[4:].upper()), (r'whore', lambda w: 'WH*RE'), (r'slut', lambda w: 'SL*T'),
          (r'prick', lambda w: 'PR*CK'), (r'(?:jack|dumb)ass', lambda w: w[:-3].upper() + '*SS'), (r'scumbag', lambda w: 'SC*MBAG'),
          (r'hell', lambda w: 'H*LL')]
def censor(line):
    hit = False
    for pat, f in CENSOR:
        def rep(m):
            nonlocal hit; hit = True; return f(m.group(0).lower())
        line = re.sub(r'\b' + pat + r'\b', rep, line, flags=re.I)
    return line, hit
slang = []
for ln in open(os.path.join(d, 'transcript.txt'), encoding='utf-8'):
    m = re.match(r'\[([^\]]+)\]\s*(.+)', ln.strip())
    if not m:
        continue
    txt, hit = censor(m.group(2))
    if hit and len(txt.split()) <= 9:
        slang.append((m.group(1), txt.upper().rstrip('.')))
open(os.path.join(td, 'slang_lines.txt'), 'w', encoding='utf-8').write(
    '\n'.join(f'[{t}] {x}' for t, x in slang) or '(transcript mein koi gaali nahi — quote / label use karo)')

text = (a.text or (slang[0][1] if slang else '')).strip()
if not text:
    print('⚠️  transcript mein gaali nahi. Claude: case ke hisaab se 2-5 lafz ki STARRED slang line banao '
          '(THUMBNAIL-DNA.md list se, jaise "SHE\'S F*CKING LYING", "YOU B*STARD", "WHAT THE H*LL?") aur dobara chalao: --text "..."')
    text = 'WHAT THE H*LL?'
STYLES = {   # competitors ke viral bodycam thumbnails ke 6 looks (data: library/THUMBNAIL-DNA.md)
    'bodycam': '- Real BODY-WORN CAMERA look over the whole image: slightly wide-angle, small white timestamp + "BODY CAM" text in the\n'
               '  top-right corner, tiny red REC dot. NO brand names, NO coloured side borders, NO glow.',
    'arrow': '- One thin hand-drawn red arrow pointing at the key person or object (hands, gun, phone, bag). No frame, NO borders.',
    'mugshot': '- Wide bodycam scene, plus a small sharp close-up of the suspect\'s face in a rounded box with a thin white outline in a\n'
               '  corner (mugshot-style inset). A thin red arrow from the inset to the suspect in the scene.',
    'split': '- Officer on one side (side / back view, uniform visible) and the suspect facing him reacting — the confrontation moment.\n'
             '  The text is the line said between them. No frame, no borders.',
    'label': '- ONE or two big label words instead of a sentence (like KAREN, SOVEREIGN, DRUNK, KILLER, with the swear word if any) next\n'
             '  to the suspect, with a thin red arrow pointing at the suspect. Text height still ~12-15%.',
    'circle': '- A red hand-drawn circle around the suspect\'s face or the key object (gun, bottle, licence, phone), plus small bodycam\n'
              '  timestamp in a corner. No side borders, no glow.',
}
cue = STYLES[a.style]
prompt = f"""Create a YouTube thumbnail, 16:9 (1280x720), photo-realistic, viral POLICE BODYCAM style.
Use the uploaded frame as the real scene and the real people: keep their exact faces, hair, clothes, the place (street / car /
house / store) and the police uniform. Do not invent different people.
- The moment of conflict: officer and suspect close together, suspect reacting (shouting, smug, shocked, crying, resisting),
  mid / waist-up framing so the scene is visible (NOT a face-only close-up).
- Clean and sharp, but NATURAL: real skin texture, slight bodycam fisheye and grain, real night / flashlight / street lighting.
  NOT plastic, NOT airbrushed, NOT glossy AI skin, no beauty filter, no HDR glow.
- Text top area, NOT huge: biggest line about 12% of image height, white bold letters with a black outline,
  the swear / key word in red. Write EXACTLY (keep the * censoring): "{text}"
{cue}
- Blur children's faces and licence plates. No real names, city names, case names, logos, watermarks, gore. Swear words ONLY censored with *.
"""
open(os.path.join(td, 'prompt.txt'), 'w', encoding='utf-8').write(prompt)
print(f'✅ {len(paths)} frames + sheet: {td}/frames_sheet.jpg')
print('   prompt:', os.path.join(td, 'prompt.txt'))
print(f'   slang lines: {len(slang)} -> out/thumb/slang_lines.txt (doosri line chahiye to prompt.txt mein text badlo)')
print(f'   style: {a.style}  (doosre: bodycam arrow mugshot split label circle — har video par alag try karo)')
print('Claude: sheet dekh kar woh frame chuno jismein confrontation + chehra saaf ho; frame + prompt.txt -> ChatGPT. Ban-ne ke baad khud check karo.')
