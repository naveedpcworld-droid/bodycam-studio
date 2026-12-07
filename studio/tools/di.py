"""Dr Insanity-level case-doc scenes (DI01-DI05 templates). build.py inko edit.json `scenes` / `cold_open` / `people` se chalata hai.

Scenes (edit.json `scenes`: [{"type", "src", "at", ...}] — `src`+`at` = case timeline mein kahan aaye, jaise case_cards):
  aerial    satellite view (asli jagah) + time label + neeche caption; "audio": {"src": "911", "s": 0, "e": 40} -> asli 911 call
            map par chalti hai (cyan waveform + captions), "photo": "photos/caller.jpg" + "name" -> caller ki photo
  desktop   computer desktop: photo viewer window (photo) + notes window (lines) + bara title ("POSSIBLE SUSPECT")
  board     evidence table: asli photos polaroid ki tarah bikhri hui, laal dhaage, dheere pan
  news      akhbar ki kataran: "paper", "date", "headline" (ASLI — scraped article se, kabhi khud se nahi) + photo
  timejump  kaala screen, laal bara text ("8 YEARS LATER") + safed subline — sirf pakki tareekhon se
Har scene: "dur" (default 5-6 s), "vo" (optional narrator line -> voice.py sc01.mp3 ...).
`cold_open`: [{"src","s","e"}] 4-8 sab se zabardast lines (har ek 4-12 s) -> phir channel naam ka sting (Dr Insanity intro).
`people`: [{"src","at","dur","name","file"|"frame"}] -> footage par photo + naam ka tag jab us banday ka zikr ho.
Photos sirf asli (agency / news / court / family photos jo news ne chhapi) — `photos/` folder mein, source URL `photos/SOURCES.txt` mein.
"""
import os, random, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

pil_font = wrap = None            # build.py set karta hai
SRCMAP = {}                       # build.py: {src_id: (file, crop)}
FPS = 30


def _rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _open(proj, x, src_file=None, crop=''):
    """photo: file path (project ke andar) ya {'frame': sec} source se."""
    if isinstance(x, str):
        return Image.open(os.path.join(proj, x)).convert('RGB')
    if x.get('src') and x['src'] in SRCMAP:          # photo kisi aur source ka frame ho sakta hai
        src_file, crop = SRCMAP[x['src']]
    fr = os.path.join(proj, 'out', f'_fr_{abs(hash(str(x))) % 10**8}.jpg')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{x["frame"]:.2f}', '-i', src_file,
                    *(['-vf', f'crop={crop}'] if crop else []), '-frames:v', '1', fr], capture_output=True)
    im = Image.open(fr).convert('RGB'); im.load(); os.remove(fr); return im


def _shadow(card, r=14, off=(10, 14), alpha=170):
    sh = Image.new('RGBA', (card.width + 80, card.height + 80), (0, 0, 0, 0))
    m = Image.new('L', card.size, alpha)
    sh.paste((0, 0, 0, 255), (40 + off[0], 40 + off[1]), m)
    sh = sh.filter(ImageFilter.GaussianBlur(r)); sh.alpha_composite(card, (40, 40)); return sh


def _tag(d, W, H, text, f):
    """[ACTUAL PHOTOS] / [ACTUAL RECORDING] chhota tag neeche-baayen (Dr Insanity jaisa)."""
    d.text((34, H - 64), text, font=f, fill=(225, 225, 225))


# ---------------------------------------------------------------- aerial
def aerial_png(T, A, path, map_png_fn, tmp):
    """satellite (Esri) high zoom, natural colours (map card ki tarah andhera nahi), 2x size (smooth push ke liye)."""
    W, H = T['size']; T2 = dict(T, size=[W * 2, H * 2])
    raw = tmp + '.raw.png'
    map_png_fn(T2, {'place': A.get('place'), 'lat': A.get('lat'), 'lon': A.get('lon'), 'zoom': A.get('zoom', 18),
                    'label': ' ', 'natural': True}, raw)
    im = Image.open(raw).convert('RGB'); os.remove(raw)
    im = ImageEnhance.Color(im).enhance(1.15)
    d = ImageDraw.Draw(im, 'RGBA'); s = 2
    if A.get('time'):
        f = pil_font('mono', 52 * s); d.text((84 * s, 88 * s), A['time'].upper(), font=f, fill='white', stroke_width=3 * s, stroke_fill=(0, 0, 0))
    if A.get('label'):                                         # upar-baen (neeche captions aati hain)
        f = pil_font('bold', 58 * s); f2 = pil_font('sans', 30 * s)
        d.text((84 * s, 156 * s), A['label'].upper(), font=f, fill='white', stroke_width=3 * s, stroke_fill=(0, 0, 0))
        if A.get('sub'):
            d.text((86 * s, 236 * s), A['sub'].upper(), font=f2, fill=(235, 235, 235), stroke_width=2 * s, stroke_fill=(0, 0, 0))
    if A.get('pin', True):                                     # chhota laal location ring
        cx, cy = W * s / 2, H * s / 2
        for rr, a in ((34, 255), (60, 110)):
            d.ellipse([cx - rr * s, cy - rr * s, cx + rr * s, cy + rr * s], outline=(230, 30, 30, a), width=7 * s)
    d.text((20 * s, H * s - 34 * s), 'Imagery © Esri, Maxar, Earthstar Geographics', font=pil_font('sans', 18 * s), fill=(200, 200, 200))
    im.save(path)


def person_card(proj, photo, name, w=330, src_file=None, crop=''):
    """photo + naam ki patti (map / desktop / footage par)."""
    im = _open(proj, photo, src_file, crop); im.thumbnail((w, int(w * 1.15)))
    pad = 8; nh = 54 if name else 0
    c = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad + nh), (250, 250, 250, 255))
    c.paste(im, (pad, pad))
    if name:
        d = ImageDraw.Draw(c); f = pil_font('bold', 34)
        d.rectangle([0, im.height + 2 * pad, c.width, c.height], fill=(16, 16, 18))
        d.text(((c.width - d.textlength(name.upper(), font=f)) / 2, im.height + 2 * pad + 8), name.upper(), font=f, fill='white')
    return _shadow(c)


# ---------------------------------------------------------------- desktop
def desktop_png(T, D, proj, path, src_file=None, crop=''):
    """generic computer desktop (kisi brand ka logo nahi): photo window + notes window + title."""
    W, H = T['size']; acc = _rgb(T['card']['accent'])
    bg = Image.new('RGB', (W, H)); g = ImageDraw.Draw(bg)
    for y in range(H):                                          # dark-blue gradient wallpaper
        t = y / H; g.line([(0, y), (W, y)], fill=(int(8 + 10 * t), int(34 + 30 * (1 - t)), int(78 + 60 * (1 - t))))
    bg = bg.convert('RGBA'); d = ImageDraw.Draw(bg)
    def window(x, y, w, h, title):
        win = Image.new('RGBA', (w, h), (32, 34, 38, 255)); wd = ImageDraw.Draw(win)
        wd.rectangle([0, 0, w, 40], fill=(22, 23, 26)); wd.text((16, 9), title, font=pil_font('sans', 22), fill=(220, 220, 220))
        for i, c in enumerate(((200, 200, 200), (200, 200, 200), (230, 70, 70))):
            wd.text((w - 110 + i * 36, 6), ('—', '□', '✕')[i], font=pil_font('sans', 22), fill=c)
        return win
    if D.get('photo'):
        im = _open(proj, D['photo'], src_file, crop); im.thumbnail((int(W * 0.5), int(H * 0.62)))
        w1 = window(0, 0, im.width + 24, im.height + 64, 'Photos — ' + (D.get('file_name') or 'evidence.jpg'))
        w1.paste(im, (12, 52)); bg.alpha_composite(_shadow(w1), (int(W * 0.06) - 40, int(H * 0.12) - 40))
        x2 = int(W * 0.06) + w1.width + 30
    else:
        x2 = int(W * 0.2)
    lines = D.get('lines') or []
    if lines:
        f = pil_font('sans', 32); wn = max(560, int(W - x2 - W * 0.06))
        body = []
        for ln in lines:
            body += wrap(d, '• ' + ln, f, wn - 60)
        w2 = window(0, 0, wn, 80 + 46 * len(body) + 30, D.get('notes_name') or 'case_notes.txt')
        wd = ImageDraw.Draw(w2)
        for i, ln in enumerate(body):
            wd.text((28, 66 + 46 * i), ln, font=f, fill=(235, 235, 235))
        bg.alpha_composite(_shadow(w2), (x2 - 40, int(H * 0.2) - 40))
    if D.get('title'):
        f = pil_font('bold', 84); t = D['title'].upper(); tw = d.textlength(t, font=f)
        x = int(W * 0.06); y = int(H * 0.80)
        d.text((x, y), t, font=f, fill='white', stroke_width=3, stroke_fill=(0, 0, 0))
        d.rectangle([x, y + 104, x + min(tw, 300), y + 113], fill=acc)
    bg.convert('RGB').save(path)


# ---------------------------------------------------------------- evidence table / board
def board_png(T, B, proj, path, src_file=None, crop=''):
    """dark lakdi ki table par asli photos (polaroid) bikhri hui + laal dhaage. 2x size — dheere pan ke liye."""
    W, H = T['size']; s = 2; rnd = random.Random(str(B.get('photos')))
    bg = Image.new('RGB', (W * s, H * s), (40, 27, 18)); d = ImageDraw.Draw(bg)
    for y in range(0, H * s, 6):                                # wood grain
        c = 34 + int(14 * abs(((y * 7919) % 97) / 97 - 0.5))
        d.line([(0, y), (W * s, y + rnd.randint(-8, 8))], fill=(c + 10, int(c * 0.72), int(c * 0.48)), width=6)
    bg = bg.filter(ImageFilter.GaussianBlur(3)).convert('RGBA')
    photos = B.get('photos') or []; n = len(photos); pins = []
    cols = 3 if n > 4 else max(1, n); rows = (n + cols - 1) // cols
    for i, p in enumerate(photos):
        ph = p if isinstance(p, dict) and 'frame' in p else (p.get('file') if isinstance(p, dict) else p)
        cap = p.get('caption', '') if isinstance(p, dict) else ''
        im = _open(proj, ph, src_file, crop); im.thumbnail((int(W * s * 0.30), int(H * s * 0.38)))
        pad = 16 * s // 2; cap_h = 60 if cap else pad
        card = Image.new('RGBA', (im.width + 2 * pad, im.height + pad + cap_h), (240, 237, 228, 255)); card.paste(im, (pad, pad))
        if cap:
            cd = ImageDraw.Draw(card); f = pil_font('marker' if False else 'bold', 40)
            cd.text(((card.width - cd.textlength(cap.upper(), font=f)) / 2, im.height + pad + 8), cap.upper(), font=f, fill=(30, 30, 30))
        card = _shadow(card).rotate(rnd.uniform(-9, 9), expand=True, resample=Image.BICUBIC)
        cx = int((i % cols + 0.5) * W * s / cols + rnd.uniform(-60, 60)); cy = int((i // cols + 0.5) * H * s / rows + rnd.uniform(-40, 40))
        bg.alpha_composite(card, (max(0, cx - card.width // 2), max(0, cy - card.height // 2))); pins.append((cx, cy - card.height // 2 + 70))
    d = ImageDraw.Draw(bg)
    for a, b in zip(pins, pins[1:]):                            # laal dhaage
        d.line([a, b], fill=(200, 24, 24), width=5)
    for x, y in pins:
        d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=(215, 30, 30))
    im = bg.convert('RGB'); dd = ImageDraw.Draw(im)
    _tag(dd, W * s, H * s, '[ACTUAL PHOTOS]', pil_font('mono', 44))
    im.save(path)


# ---------------------------------------------------------------- newspaper clipping
def news_png(T, N, proj, path, src_file=None, crop=''):
    """akhbar ki kataran — headline / paper / date ASLI honi chahiye (scraped). Body text unreadable lines (jaan boojh kar)."""
    W, H = T['size']; s = 2
    bg = Image.new('RGB', (W * s, H * s), (14, 14, 16)).convert('RGBA')
    pw, ph = int(W * s * 0.62), int(H * s * 0.86)
    paper = Image.new('RGBA', (pw, ph), (236, 231, 218, 255)); d = ImageDraw.Draw(paper)
    m = 50; y = 40
    if N.get('paper'):
        f = pil_font('serif', 92); t = N['paper']; d.text(((pw - d.textlength(t, font=f)) / 2, y), t, font=f, fill=(20, 20, 20)); y += 120
        d.line([(m, y), (pw - m, y)], fill=(30, 30, 30), width=4); y += 14
    if N.get('date'):
        f = pil_font('serif', 34); d.text((m, y), N['date'], font=f, fill=(60, 60, 60)); y += 60
    f = pil_font('serif', 92)
    for ln in wrap(d, N['headline'], f, pw - 2 * m)[:3]:
        d.text((m, y), ln, font=f, fill=(15, 15, 15)); y += 112
    y += 20
    if N.get('photo'):
        im = _open(proj, N['photo'], src_file, crop).convert('L').convert('RGB'); im = im.resize((pw - 2 * m, int((pw - 2 * m) * im.height / im.width)))
        if im.height > int(ph * 0.45):
            im = im.crop((0, 0, im.width, int(ph * 0.45)))
        paper.paste(im, (m, y)); y += im.height + 24
    rnd = random.Random(N['headline'])
    while y < ph - 60:                                          # unreadable body lines (koi naqli text nahi)
        d.rectangle([m, y, m + rnd.randint(int(pw * 0.55), pw - 2 * m), y + 12], fill=(150, 146, 136)); y += 30
    paper = _shadow(paper, r=24).rotate(-2.5, expand=True, resample=Image.BICUBIC)
    bg.alpha_composite(paper, ((W * s - paper.width) // 2, (H * s - paper.height) // 2))
    bg.convert('RGB').save(path)


# ---------------------------------------------------------------- time-jump + sting
def timejump_png(T, J, path):
    W, H = T['size']; im = Image.new('RGB', (W, H), (6, 6, 8)); d = ImageDraw.Draw(im)
    f = pil_font('bold', 150); t = J['text'].upper(); y = H // 2 - 120
    for ln in wrap(d, t, f, W * 0.86)[:2]:
        tw = d.textlength(ln, font=f)
        glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
        gd.text(((W - tw) / 2, y), ln, font=f, fill=(255, 30, 30, 160)); glow = glow.filter(ImageFilter.GaussianBlur(14))
        im.paste(glow, (0, 0), glow); d = ImageDraw.Draw(im)
        d.text(((W - tw) / 2, y), ln, font=f, fill=(235, 30, 30)); y += 160
    if J.get('sub'):
        f2 = pil_font('bold', 54); st = J['sub'].upper(); d.text(((W - d.textlength(st, font=f2)) / 2, y + 20), st, font=f2, fill=(240, 240, 240))
    im.save(path)


def sting_png(T, name, path):
    """cold open ke baad channel naam (Dr Insanity ka intro sting jaisa) — student ka apna CHANNEL_NAME."""
    W, H = T['size']; im = Image.new('RGB', (W, H), (4, 4, 6)); d = ImageDraw.Draw(im)
    f = pil_font('bold', 170); t = name.upper(); tw = d.textlength(t, font=f); x, y = (W - tw) / 2, H / 2 - 110
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).text((x, y), t, font=f, fill=(255, 0, 0, 200))
    glow = glow.filter(ImageFilter.GaussianBlur(22)); im.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(im); d.text((x, y), t, font=f, fill=(200, 10, 16)); im.save(path)


# ---------------------------------------------------------------- render a still scene (push-in, optional audio / waveform / vo)
def render_scene(T, png, out, d, h264_args, AUD, ass_file=None, fonts_dir='', audio=None, vo=None, wave=False, push=True, fade=True):
    """png (1x ya 2x) -> mp4: smooth push-in (no shake), optional asli audio (src file, s, e) + cyan waveform, ya narrator vo."""
    if os.path.exists(out):
        return
    W, H = T['size']; n = int(d * FPS)
    src_w = Image.open(png).size[0]
    if push:
        # bari image par dheema zoom: 1.0 -> 1.07, centre — float zoompan 2x image se jitter nahi aata
        v = (f"[0:v]scale={W * 2}:{H * 2},zoompan=z='1+0.07*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
             f":d={n}:s={W}x{H}:fps={FPS}")
    else:
        v = f'[0:v]scale={W}:{H},fps={FPS}'
    v += ',format=yuv420p'
    if fade:
        v += f',fade=t=in:st=0:d=0.35,fade=t=out:st={max(0, d - 0.35):.2f}:d=0.35'
    # push: ek hi frame input (zoompan usi se n frames banata hai); warna loop
    cmd = ['ffmpeg', '-v', 'error', '-y'] + (['-i', png] if push else ['-loop', '1', '-t', f'{d:.3f}', '-i', png])
    fc = [v + '[v0]']; last = 'v0'
    if audio:
        f_, s, e = audio
        cmd += ['-ss', f'{s:.2f}', '-t', f'{d:.3f}', '-i', f_]
        fc.append('[1:a]loudnorm=I=-16:TP=-1.5,aresample=48000,asplit=2[a][aw]')
        if wave:
            fc.append(f"[aw]showwaves=s={int(W * 0.5)}x160:mode=cline:colors=0x2FE6FF:rate={FPS},format=rgba,colorchannelmixer=aa=0.9[w]")
            fc.append(f"[{last}][w]overlay=x=(W-w)/2:y=H*0.62[vw]"); last = 'vw'
        else:
            fc.append('[aw]anullsink')
        amap = '[a]'
    elif vo:
        cmd += ['-i', vo]; fc.append('[1:a]loudnorm=I=-16:TP=-1.5,aresample=48000,adelay=300|300,apad[a]'); amap = '[a]'
    else:
        cmd += ['-f', 'lavfi', '-t', f'{d:.3f}', '-i', 'anullsrc=r=48000:cl=stereo']; amap = '1:a'
    if ass_file:
        fc.append(f"[{last}]subtitles=f={ass_file}:fontsdir={fonts_dir}[vs]"); last = 'vs'
    cmd += ['-filter_complex', ';'.join(fc), '-map', f'[{last}]', '-map', amap, *h264_args(), '-r', str(FPS), *AUD,
            '-t', f'{d:.3f}', out + '.tmp.mp4']
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(out + '.tmp.mp4'):
        raise RuntimeError('scene render fail: ' + r.stderr[-600:])
    os.replace(out + '.tmp.mp4', out)
