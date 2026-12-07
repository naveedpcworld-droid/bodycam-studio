#!/usr/bin/env python3
"""Step 5 — thumbnail ke liye: case ke best frames (sab sources) + ChatGPT prompt + starred slang.

  python3 studio/tools/thumbnail.py <project>                          # out/thumb/frames_sheet.jpg + frame_XX.jpg + prompt.txt
  python3 studio/tools/thumbnail.py <project> --style yellow --text '"FOR NO F*CKING REASON!"'
  python3 studio/tools/thumbnail.py <project> --at bodycam:123           # is source ke is second ka frame bhi

ChatGPT (student ka apna account) mein: prompt.txt paste + chuna hua frame upload (+ optional style ref).
Rules: 16:9, asli lamha (cop + banda), asli quote, koi naam / shehar nahi, koi red lafz / collage nahi. DNA: library/THUMBNAIL-DNA.md
"""
import argparse, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import proj_dir, load_json, save_json, dur, TEMPLATES, sources
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser(); ap.add_argument('project'); ap.add_argument('--at', action='append', default=[], help='src:second')
ap.add_argument('--text', help='thumbnail text = HAMESHA starred slang (transcript ki gaali, ya case ke hisaab se) — normal text nahi')
ap.add_argument('--style', choices=['yellow', 'white', 'whiteyellow', 'lime', 'orange', 'oneword', 'stack', 'side', 'bottom', 'arrow', 'circle', 'inset', 'rec', 'zoom', 'action', 'emoji', 'plain', 'bubble', 'label', 'duo', 'cyan', 'vignette', 'arrowcircle', 'underline', 'marker', 'night', 'objcircle', 'question', 'kicker', 'mugshot'], default=None,
               help='thumbnail look — library/THUMBNAIL-DNA.md dekho')
ap.add_argument('--who', choices=['both', 'suspect', 'object', 'cop'], help='thumbnail mein kaun (na do to random, competitors ke hisaab se)')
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
    if not hit:
        continue
    w = txt.split()
    if len(w) > 7:                        # lambi line: gaali ke aas paas ke 5-6 lafz
        k = next(i for i, x in enumerate(w) if '*' in x)
        w = w[max(0, k - 2):k + 4]
    slang.append((m.group(1), ' '.join(w).upper().rstrip('.,') + ('!' if not w[-1].endswith(('?', '!')) else '')))
open(os.path.join(td, 'slang_lines.txt'), 'w', encoding='utf-8').write(
    '\n'.join(f'[{t}] {x}' for t, x in slang) or '(transcript mein koi gaali nahi — quote / label use karo)')

# ---- variation (owner): 1000 students ek hi case banayen to bhi text + template alag — har run random ----
import random, json as _json
from slang import pick as _pick
R = random.SystemRandom()
sub = (load_json(os.path.join(d, 'case.json'), default={}) or {}).get('sub') or E.get('sub')
bank = _pick(sub, 8)
opts = [x for _, x in slang] + bank
open(os.path.join(td, 'slang_lines.txt'), 'w', encoding='utf-8').write(
    '# transcript ki asli gaaliyan:\n' + ('\n'.join(f'[{t}] {x}' for t, x in slang) or '(koi nahi)') +
    '\n# slang bank (1000+ lines, har run naya random — studio/tools/slang.py):\n' + '\n'.join(bank))
text = (a.text or R.choice(opts[:max(1, len(slang))] + bank[:4] if slang else bank)).strip()
if '*' not in text:   # HARD (owner 2026-12-07): HAR thumbnail par starred slang — normal text kabhi nahi
    print('⚠️  text mein starred slang nahi — slang_lines.txt se koi line lo, ya --text "..." (star ke saath). Abhi bank se le raha hoon.')
    text = bank[0]
used = os.path.join(td, 'used_styles.json'); U = load_json(used, default=[]) if os.path.exists(used) else []
# SIZE + JAGAH = competitors ke 151 viral thumbnails ka naap (median 14%, zyada-tar 10-15%; text khaali jagah mein banday ke BAGAL mein)
BIG = 'MEDIUM size like the top bodycam channels: biggest line only about 12-15% of image height (NOT huge, NOT a banner), 2-6 words per line'
POS = R.choice([
    'in the EMPTY space right next to the suspect (beside the head, upper-middle), never covering any face',
    'in the empty area on the RIGHT side, upper-middle, with a margin from the edges, never covering any face',
    'in the empty area on the LEFT side, centre height, with a margin from the edges, never covering any face',
    'top-right empty area with a clear margin (about 8% from the top and right edges), never covering any face',
    'top-left empty area with a clear margin (about 8% from the top and left edges), never covering any face',
])
STYLES = {   # 16 thumbnail templates (owner 2026-12-07): asli lamha + starred slang, text BARA (mobile), har video alag
    'yellow': f'- TEXT: bold YELLOW letters, thick black outline, 2 lines, {POS}, {BIG}.',
    'white': f'- TEXT: bold WHITE letters with black outline, 1-2 lines, {POS}, {BIG}.',
    'plain': f'- TEXT: in quotation marks, sentence case (not all caps), plain WHITE clean sans-serif, no outline, soft shadow, like a calm quote, {POS}; {BIG}.',
    'whiteyellow': f'- TEXT: 2 lines: first line big WHITE, second line (the swear part) even bigger YELLOW, both thick black outline, {POS}; {BIG}.',
    'lime': f'- TEXT: bold LIME-GREEN letters with thick black outline, 2 lines, {POS}, {BIG}.',
    'orange': f'- TEXT: bold ORANGE letters with thick black outline, 2 lines, {POS}, {BIG}.',
    'oneword': '- TEXT: ONLY 1-2 words of the line (the swear part), a bit bigger (about 18% of image height), yellow with thick black outline, {POS}.'.replace('{POS}', POS),
    'stack': f'- TEXT: 2-3 stacked short lines (white, last line yellow), black outline, {POS}; {BIG}.',
    'side': f'- TEXT: 2-3 short lines in sentence case, plain WHITE clean sans-serif with a soft shadow (no heavy outline), in the empty wall / sky space beside the person; {BIG}.',
    'bottom': f'- TEXT: yellow letters with black outline in the lower part beside the suspect (bottom-left or bottom-right empty area, margin from edges), 1-2 lines; {BIG}.',
    'arrow': f'- TEXT: big yellow with thick black outline, {POS}. Plus ONE thick red arrow pointing at the suspect. {BIG}.',
    'circle': f"- TEXT: big white with thick black outline, {POS}. Plus ONE thick red hand-drawn circle around the suspect's face. {BIG}.",
    'inset': f"- Scene as is, plus ONE big round circle inset (white outline) in a bottom corner: sharp zoomed close-up of the suspect's face from the same frame. TEXT yellow, {POS}; {BIG}.",
    'rec': f'- Camera-viewfinder look: white corner brackets, red "REC" dot top-left, battery icon. TEXT yellow with black outline, {POS}; {BIG}.',
    'zoom': f"- Tighter crop: the suspect's face and reaction big (about half the image), the officer's shoulder / hand in the foreground. TEXT white + yellow, {POS}; {BIG}.",
    'action': f'- The biggest action moment (hands on the suspect, door opened, window smashed, cuffs). TEXT yellow, {POS}; {BIG}.',
    'emoji': f'- TEXT yellow with black outline, {POS}, plus ONE big shocked emoji (😳 or 🤯) next to the suspect. {BIG}.',
    # ---- +13 (owner 2026-12-08: "8-15 aur design") ----
    'bubble': f'- TEXT inside ONE white comic speech bubble (black letters, thin black border) coming from the speaking person\'s mouth, {BIG}. No other text.',
    'label': f'- TEXT: one short LABEL word in big white caps (KAREN / SOVEREIGN / DRUNK / ARRESTED style, pick what fits the case) and the slang line smaller in yellow under it, black outline, {POS}; {BIG}.',
    'duo': f'- TEXT: TWO short quotes: the slang line in yellow beside the suspect, and a short reply in white beside the officer (e.g. "STEP OUT."), both black outline, each next to its speaker; {BIG}.',
    'cyan': f'- TEXT: bold LIGHT-BLUE / CYAN letters with thick black outline, 1-2 lines, {POS}; {BIG}.',
    'vignette': f'- Darken the edges (soft dark vignette) so the suspect\'s face is the bright centre of attention. TEXT white + yellow with black outline, {POS}; {BIG}.',
    'arrowcircle': f'- ONE red hand-drawn circle around the suspect\'s face AND one short red arrow pointing to it from the text. TEXT white with black outline, {POS}; {BIG}.',
    'underline': f'- TEXT: white bold with black outline, the censored swear word in YELLOW with one red hand-drawn underline stroke under it, {POS}; {BIG}.',
    'marker': f'- TEXT: hand-written WHITE marker / brush style letters (like written with a thick marker), slight tilt, black shadow, {POS}; {BIG}.',
    'night': f'- Moody night look: darker grade, red and blue police lights glowing on the people (only if lights fit the scene; otherwise just a darker evening grade). TEXT white with black outline, {POS}; {BIG}.',
    'objcircle': f'- ONE red hand-drawn circle around the key OBJECT in the frame (papers, plate, phone, licence, bag). TEXT yellow with black outline, {POS}; {BIG}.',
    'question': f'- TEXT: the slang line, with ONE big yellow question mark "?" (about 25% of image height) next to the suspect. Text white + black outline, {POS}; {BIG}.',
    'kicker': f'- TEXT: a small white kicker line on top ("BODYCAM" or "HE REALLY SAID:") and under it the slang line bigger in yellow, black outline, {POS}; {BIG}.',
    'mugshot': f'- ONE small square inset (white border, slight shadow) in a corner with a sharp close-up of the suspect\'s face like a mugshot. TEXT yellow with black outline, {POS}; {BIG}.',
}
if not a.style:      # template bhi random — pichli dafa wala nahi
    a.style = R.choice([k for k in STYLES if k not in U[-4:]] or list(STYLES))
U.append(a.style); save_json(U[-20:], used)
cue = STYLES[a.style]
_sj = ((E.get('facts') or {}).get('subject') or '').strip()
subj = ' Every person keeps EXACTLY the gender, face, age and hair they have in the uploaded frame (a woman stays a woman, a man stays a man).'
WHO = {   # competitors ke 178 viral thumbnails ka hisaab: cop+banda 33% · sirf banda 30% · cheez/scene 22% · sirf cop 16%
    'both': '- The REAL moment: the officer and the suspect BOTH visible, suspect reacting (arguing, smug, shocked, refusing, being pulled out). Mid shot, both faces clear.',
    'suspect': '- ONLY the suspect (no officer in the picture, at most a hand / arm at the edge): their face and reaction big and clear, mid shot.',
    'object': '- NO faces: the key OBJECT or scene of the case big and sharp (the fake plate, the papers, the gun, the smashed window, the car, the cuffs, the drugs).',
    'cop': '- ONLY the officer (side / back view or face), at the key moment (drawing the gun, reaching in the window, shouting an order). The suspect not shown or tiny.',
}
if not a.who:
    a.who = R.choices(list(WHO), weights=[33, 30, 22, 16])[0]
who_cue = WHO[a.who]
prompt = f"""Create a YouTube thumbnail, 16:9 (1280x720), photo-realistic, in the style of viral POLICE BODYCAM channels.
Use the uploaded frame as the real scene and the real people: keep their exact faces, GENDER, age, hair, glasses, clothes, the place (car window,
parking lot, street, hallway, doorway, store) and the police uniform. Do not swap or change any person (a man stays the same man), no extra people.{subj}
- KEEP THE FRAME'S COMPOSITION: people stay exactly where they are in the frame (same position, same size, same camera angle). Do not move, re-crop or push anyone to the side. Only enhance + add the text.
- Do NOT add anything that is not in the frame: no gun, knife, taser, blood, injury, handcuffs or action that did not happen. Only what the frame shows.
{who_cue}
- Bright, sharp, slightly more saturated daylight (or real night with police lights), but NATURAL: real skin texture, no plastic AI skin,
  no beauty filter, no HDR glow, no cartoon. Keep the real body-camera fisheye feel.
- NOT a composite collage, NOT podcast faces, NOT big banners or coloured boxes with titles, NO red words, NO coloured borders, NO glow.
{cue}
- The text is a censored swear line (bodycam slang). Write EXACTLY this text, keep every * exactly: {text}
- Blur children's faces and licence plates. No real names, city names, logos, watermarks, gore. Swear words ONLY censored with *.
"""
open(os.path.join(td, 'prompt.txt'), 'w', encoding='utf-8').write(prompt)
print(f'✅ {len(paths)} frames + sheet: {td}/frames_sheet.jpg')
print('   prompt:', os.path.join(td, 'prompt.txt'))
print(f'   text: {text}   (aur options: out/thumb/slang_lines.txt — transcript {len(slang)} + bank {len(bank)})')
print(f'   who: {a.who}  (frame aisa chuno jismein yehi ho)')
print(f'   style: {a.style}  (doosre: 16 templates: studio/templates/THUMB-TEMPLATES.jpg — har video par alag, slang HAR style mein)')
print('Claude: sheet se woh frame chuno jismein cop + banda dono hon aur banda react kar raha ho; frame + prompt.txt -> ChatGPT. Ban-ne ke baad khud check karo.')
