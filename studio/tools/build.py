#!/usr/bin/env python3
"""Step 4 — final video: template + ORIGINAL bodycam / 911 / interrogation / court audio + burned captions + hook +
section cards (THE 911 CALL / THE BODYCAM / ...) + chapter cards + blur + marks / map / case cards.

  python3 studio/tools/build.py <project> --template B04
  python3 studio/tools/build.py <project> --template B03 --preview 90         # sirf pehle 90s body (jaldi check)
  python3 studio/tools/build.py <project> --template B03 --still 600          # 1 frame jpg (pehli source, 600s)
  python3 studio/tools/build.py <project> --template B03 --still 95 --src bodycam2

Output: studio/projects/<p>/out/FINAL.mp4 (preview: PREVIEW.mp4, still: STILL.jpg)
Asli awaaz kabhi mute nahi hoti. Music nahi. Narrator VO (voice.py) sirf intro / section / chapter cards par.
"""
import argparse, hashlib, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (proj_dir, load_json, load_template, dur, has_audio, h264_args, need_ffmpeg, font, ass_path,
                    cat_path, fmt_t, FPS, ASSETS)
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import extras, di

FAMILY = {'bold': 'Anton', 'sans': 'Inter', 'serif': 'Playfair Display', 'mono': 'Courier Prime'}
DEF = {'size': [1920, 1080], 'bg': 'blur', 'bg_color': '0B0B0D', 'box': None, 'grade': '', 'chrome': 'none', 'chrome_opts': {},
       'caption': {'mode': 'pop', 'font': 'sans', 'size': 58, 'color': 'FFFFFF', 'hl': 'FFD400', 'outline': 4, 'box': False,
                   'y': 0.90, 'words': 6, 'upper': False},
       'hook': {'font': 'bold', 'size': 104, 'color': 'FFFFFF', 'accent': 'E10600', 'y': 0.16},
       'card': {'font': 'bold', 'size': 120, 'color': 'FFFFFF', 'accent': 'E10600', 'label': 'CHAPTER', 'min': 3.0},
       'clock': False, 'clock_start': 52327, 'clock_pos': 'bl', 'clock_date': '', 'tag': False, 'features': []}


def merge(a, b):
    o = dict(a)
    for k, v in (b or {}).items():
        o[k] = merge(a[k], v) if isinstance(v, dict) and isinstance(a.get(k), dict) else v
    return o


def rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ass_col(h, alpha='00'):
    r, g, b = rgb(h); return f'&H{alpha}{b:02X}{g:02X}{r:02X}'


def ass_t(t):
    t = max(0, t); return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'


def esc(s):
    return s.replace('\\', '').replace('{', '(').replace('}', ')').replace('\n', ' ')


def pil_font(kind, size):
    p = font(kind)
    return ImageFont.truetype(p, size) if p else ImageFont.load_default()


def wrap(draw, text, fnt, maxw):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=fnt) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    return lines + ([cur] if cur else [])


# ---------------------------------------------------------------- chrome (static frame around / over the video)
def draw_chrome(T, E, path):
    W, H = T['size']; bx, by, bw, bh = T['box']; o = T['chrome_opts']; kind = T['chrome']
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    acc = rgb(o.get('accent', T['hook']['accent']))
    if kind == 'casefile':
        px = bx + bw + 30
        d.rectangle([bx - 4, by - 4, bx + bw + 3, by + bh + 3], outline=(255, 255, 255, 70), width=3)
        d.rectangle([px, by, W - 40, by + bh], fill=(14, 14, 18, 235), outline=(255, 255, 255, 40), width=2)
        d.rectangle([px, by, W - 40, by + 70], fill=acc + (255,))
        d.text((px + 24, by + 14), o.get('header', 'CASE FILE'), font=pil_font('bold', 44), fill='white')
        y = by + 100; f1 = pil_font('mono', 26); f2 = pil_font('sans', 34)
        facts = [(k.upper(), v) for k, v in (E.get('facts') or {}).items() if v]
        for k, v in facts[:5]:
            d.text((px + 24, y), k, font=f1, fill=(170, 170, 170)); y += 34
            for ln in wrap(d, str(v), f2, W - 40 - px - 48)[:3]:
                d.text((px + 24, y), ln, font=f2, fill='white'); y += 44
            y += 22
        st = o.get('stamp', 'INTERROGATION')
        sf = pil_font('bold', 54); sw = d.textlength(st, font=sf)
        stamp = Image.new('RGBA', (int(sw) + 40, 90), (0, 0, 0, 0)); sd = ImageDraw.Draw(stamp)
        sd.rectangle([2, 2, sw + 37, 87], outline=acc + (220,), width=5); sd.text((20, 10), st, font=sf, fill=acc + (220,))
        stamp = stamp.rotate(8, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(stamp, (int(px + (W - 40 - px - stamp.width) / 2), by + bh - stamp.height - 30))
    elif kind == 'desktop':
        tb = 44
        d.rectangle([bx - 2, by - tb, bx + bw + 1, by - 1], fill=(32, 32, 36, 255))
        d.rectangle([bx - 2, by - tb, bx + bw + 1, by + bh + 1], outline=(70, 70, 78, 255), width=2)
        d.text((bx + 16, by - tb + 9), o.get('title', 'interview_room_02.mp4 - Media Player'), font=pil_font('sans', 22), fill=(230, 230, 230))
        for i, c in enumerate([(200, 60, 60), (90, 90, 96), (90, 90, 96)]):
            x = bx + bw - 46 * (i + 1); d.rectangle([x, by - tb, x + 46, by - 1], fill=c + (255,) if i == 0 else (32, 32, 36, 255))
            d.text((x + 15, by - tb + 6), '✕—□'[i] if i else 'X', font=pil_font('sans', 22), fill='white')
        d.rectangle([0, H - 52, W, H], fill=(20, 20, 24, 240))
        d.rectangle([14, H - 42, 46, H - 10], fill=acc + (255,))
        d.text((W - 150, H - 40), o.get('clock_text', '2:14 AM'), font=pil_font('sans', 24), fill='white')
        for side in o.get('notes', []):              # optional sticky notes: [{"x":..,"y":..,"text":..}]
            nf = pil_font('mono', 28); x, y = side['x'], side['y']
            lines = wrap(d, side['text'], nf, 300)
            d.rectangle([x, y, x + 330, y + 30 + 38 * len(lines)], fill=(250, 225, 120, 245))
            for i, ln in enumerate(lines):
                d.text((x + 15, y + 15 + 38 * i), ln, font=nf, fill=(30, 30, 30))
    elif kind == 'securitycam':
        L = 60; c = (255, 255, 255, 200)
        for (x, y, dx, dy) in [(bx + 30, by + 30, 1, 1), (bx + bw - 30, by + 30, -1, 1), (bx + 30, by + bh - 30, 1, -1),
                               (bx + bw - 30, by + bh - 30, -1, -1)]:
            d.line([x, y, x + dx * L, y], fill=c, width=5); d.line([x, y, x, y + dy * L], fill=c, width=5)
        d.ellipse([bx + 70, by + 66, bx + 96, by + 92], fill=(230, 20, 20, 255))
        d.text((bx + 108, by + 58), 'REC', font=pil_font('mono', 36), fill='white')
        cam = o.get('cam', 'CAM 02  ·  INTERVIEW ROOM B'); cf = pil_font('mono', 32)
        d.text((bx + bw - 70 - d.textlength(cam, font=cf), by + 60), cam, font=cf, fill='white')
    elif kind == 'vertical_band':
        title = (E.get('title_card') or o.get('title') or '').upper()
        d.rectangle([0, 0, W, by - 20], fill=(0, 0, 0, 0))
        tf = pil_font('bold', 86); y = max(80, by - 60 - 100 * len(wrap(d, title, tf, W - 120)))
        for ln in wrap(d, title, tf, W - 120)[:3]:
            d.text(((W - d.textlength(ln, font=tf)) / 2, y), ln, font=tf, fill='white', stroke_width=5, stroke_fill='black'); y += 100
    elif kind == 'frame':                          # glowing TV-style frame around the box
        for i in range(18, 0, -2):
            d.rectangle([bx - i, by - i, bx + bw + i, by + bh + i], outline=acc + (int(110 * (1 - i / 18)) + 20,), width=2)
        d.rectangle([bx - 3, by - 3, bx + bw + 2, by + bh + 2], outline=acc + (255,), width=4)
        if o.get('label'):
            lf = pil_font('bold', 46); lw = d.textlength(o['label'], font=lf)
            d.rectangle([bx, by - 78, bx + lw + 40, by - 18], fill=acc + (255,))
            d.text((bx + 20, by - 74), o['label'], font=lf, fill='white')
    elif kind in ('bodycam', 'dashcam'):              # generic body-worn / in-car camera overlay (no brand names)
        lab = o.get('label', 'BODY CAM' if kind == 'bodycam' else 'DASHCAM  ·  UNIT 14'); f = pil_font('mono', 34)
        tw = d.textlength(lab, font=f); x = bx + 150; y = by + 30        # LEFT side: real AXON / WatchGuard stamp is top-right
        d.rectangle([x - 16, y - 8, x + tw + 16, y + 46], fill=(0, 0, 0, 120))
        d.text((x, y), lab, font=f, fill=(255, 255, 255, 235))
        if kind == 'bodycam':
            d.ellipse([bx + 40, by + 40, bx + 62, by + 62], fill=(230, 20, 20, 255))
            d.text((bx + 74, by + 32), 'REC', font=pil_font('mono', 32), fill='white')
        else:
            for i in range(3):
                d.rectangle([bx + 40 + i * 26, by + 40, bx + 58 + i * 26, by + 58], fill=(230, 30, 30, 255) if i == 0 else (40, 90, 230, 255))
    elif kind == 'courtroom':                        # lower-third bar
        lab = o.get('label', 'SENTENCING HEARING'); f = pil_font('bold', 44); tw = d.textlength(lab, font=f)
        d.rectangle([bx + 40, by + bh - 150, bx + 80 + tw, by + bh - 86], fill=acc + (235,))
        d.text((bx + 60, by + bh - 146), lab, font=f, fill='white')
    elif kind == 'letterbox':
        pass                                       # bg_color + box already make the bars
    if o.get('watermark'):
        d.text((40, 30), o['watermark'], font=pil_font('sans', 26), fill=(255, 255, 255, 120))
    im.save(path)


# ---------------------------------------------------------------- captions (ASS)
def ass_header(T):
    W, H = T['size']; c = T['caption']; h = T['hook']; bx, by, bw, bh = T['box']
    cap_b = 3 if c['box'] else 1
    mv = int(H * (1 - c['y']))
    styles = [
        f"Style: Cap,{FAMILY.get(c['font'], 'Inter')},{c['size']},{ass_col(c['color'])},{ass_col(c['hl'])},&H00000000,"
        f"{'&H70000000' if c['box'] else '&H96000000'},-1,0,0,0,100,100,0,0,{cap_b},{c['outline']},1,2,{bx + 40},{W - bx - bw + 40},{mv},1",
        f"Style: Hook,{FAMILY.get(h['font'], 'Anton')},{h['size']},{ass_col(h['color'])},{ass_col(h['accent'])},&H00000000,&H96000000,"
        f"-1,0,0,0,100,100,0,0,1,6,2,8,80,80,{int(H * h['y'])},1",
        (f"Style: Clock,Courier Prime,34,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,2,0,1,"
         f"{bx + 70},0,{H - by - bh + 60},1" if T.get('clock_pos', 'bl') == 'bl' else
         f"Style: Clock,Courier Prime,34,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,2,0,9,"
         f"0,{W - bx - bw + 40},{by + 92},1"),
        f"Style: Tag,Inter,34,&H00FFFFFF,&H00FFFFFF,{ass_col(h['accent'])},{ass_col(h['accent'])},-1,0,0,0,100,100,1,0,3,10,0,7,"
        f"{bx + 44},0,{by + 40},1"]
    return ('[Script Info]\nScriptType: v4.00+\nPlayResX: %d\nPlayResY: %d\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n'
            '[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, '
            'Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, '
            'MarginR, MarginV, Encoding\n%s\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, '
            'Effect, Text\n') % (W, H, '\n'.join(styles))


def ev(s, e, style, text, layer=0):
    return f'Dialogue: {layer},{ass_t(s)},{ass_t(e)},{style},,0,0,0,,{text}\n'


def caption_events(T, words, s0, s1):
    """words [[start,end,word]] in source time -> events relative to piece start s0."""
    c = T['caption']; out = []
    ws = [w for w in words if s0 <= w[0] < s1 and w[2].strip()]
    chunks, cur = [], []
    for w in ws:
        if cur and (len(cur) >= c['words'] or w[0] - cur[-1][1] > 0.6 or cur[-1][2].strip()[-1:] in '.?!'):
            chunks.append(cur); cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    for i, ch in enumerate(chunks):
        nxt = chunks[i + 1][0][0] if i + 1 < len(chunks) else s1
        end = min(ch[-1][1] + 0.25, nxt, s1)
        toks = [esc(w[2].strip().upper() if c['upper'] else w[2].strip()) for w in ch]
        if c['mode'] == 'pop':
            for j, w in enumerate(ch):
                ws_ = w[0] if j else ch[0][0]
                we = ch[j + 1][0] if j + 1 < len(ch) else end
                txt = ' '.join(('{\\c%s}%s{\\c%s}' % (ass_col(c['hl']), t, ass_col(c['color']))) if k == j else t
                               for k, t in enumerate(toks))
                out.append(ev(ws_ - s0, we - s0, 'Cap', txt))
        else:
            out.append(ev(ch[0][0] - s0, end - s0, 'Cap', ' '.join(toks)))
    return out


# ---------------------------------------------------------------- pieces
def detect_crop(src, L):
    """baked-in black bars (bahut si police videos 4:3 + kaali patti) -> 'w:h:x:y' ya ''."""
    from collections import Counter
    seen = Counter()
    for f in (0.15, 0.35, 0.55, 0.75):
        r = subprocess.run(['ffmpeg', '-hide_banner', '-ss', f'{L * f:.1f}', '-i', src, '-t', '3', '-vf', 'cropdetect=24:2:0',
                            '-an', '-f', 'null', '-'], capture_output=True, text=True).stderr
        for ln in r.splitlines():
            if 'crop=' in ln:
                seen[ln.rsplit('crop=', 1)[1].strip()] += 1
    if not seen:
        return ''
    c = seen.most_common(1)[0][0]; w, h, x, y = map(int, c.split(':'))
    from common import video_size
    W0, H0 = video_size(src)
    return c if (w < W0 - 16 or h < H0 - 16) and w > W0 * 0.4 and h > H0 * 0.4 else ''



def video_graph(T, src_label, has_chrome, ass_file, dur_s, overlays=(), crop='', blurs=()):
    W, H = T['size']; bx, by, bw, bh = T['box']
    g = f'[{src_label}]setpts=PTS-STARTPTS,' + (f'crop={crop},' if crop else '') + f'fps={FPS},setsar=1'
    for k, (a0, b0, x, y, w, hh) in enumerate(blurs):   # faces / plates / kids: strong blur box, piece time
        g += (f'[pb{k}];[pb{k}]split=2[pm{k}][pc{k}];[pc{k}]crop=w=iw*{w:.4f}:h=ih*{hh:.4f}:x=iw*{x:.4f}:y=ih*{y:.4f},boxblur=luma_radius=min(28\\,min(w\\,h)/2-1):luma_power=4:chroma_radius=min(28\\,min(cw\\,ch)/2-1):chroma_power=4[pz{k}];'
              f"[pm{k}][pz{k}]overlay=x=main_w*{x:.4f}:y=main_h*{y:.4f}:enable='between(t,{a0:.2f},{b0:.2f})'")
    g += ',split=2[a][b];'
    if T['bg'] == 'blur':
        g += f'[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=24:2,eq=brightness=-0.18[bg];'
    else:
        g += f'[a]nullsink;color=c=0x{T["bg_color"]}:s={W}x{H}:r={FPS}:d={dur_s:.3f}[bg];'
    grade = (',' + T['grade']) if T['grade'] else ''
    g += f'[b]scale={bw}:{bh}:force_original_aspect_ratio=decrease{grade}[fg];'
    g += f'[bg][fg]overlay=x={bx}+({bw}-w)/2:y={by}+({bh}-h)/2:shortest=1[v1];'
    last = 'v1'
    if has_chrome:
        g += '[v1][1:v]overlay=0:0:shortest=1[v2];'; last = 'v2'
    base = 2 if has_chrome else 1
    for k, (png, a, b, x, y) in enumerate(overlays):          # postcard photos slide in from the side
        W0 = T['size'][0]; st = 0.35
        xe = f"if(lt(t-{a:.2f},{st}),{W0 if x > W0 / 2 else -900}+({x}-{W0 if x > W0 / 2 else -900})*(t-{a:.2f})/{st},{x})"
        g += f"[{last}][{base + k}:v]overlay=x='{xe}':y={y}:enable='between(t,{a:.2f},{b:.2f})':shortest=1[o{k}];"; last = f'o{k}'
    fd = os.path.join(ASSETS, 'fonts')
    g += f'[{last}]subtitles=f={ass_path(ass_file)}:fontsdir={ass_path(fd)}[v]'
    return g


AUD = ['-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2']


def enc(cmd, out):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(out):
        raise RuntimeError(f'ffmpeg fail for {os.path.basename(out)}:\n{r.stderr[-900:]}')


def render_src_piece(T, src, s, e, ass_text, chrome_png, out, still=False, overlays=(), crop='', blurs=()):
    if os.path.exists(out):
        return
    assf = out + '.ass'
    open(assf, 'w', encoding='utf-8').write(ass_text)
    d = e - s
    cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{s:.3f}', '-t', f'{d:.3f}', '-i', src]
    if chrome_png:
        cmd += ['-loop', '1', '-i', chrome_png]
    for o in overlays:
        cmd += ['-loop', '1', '-i', o[0]]
    g = video_graph(T, '0:v', bool(chrome_png), assf, d, overlays, crop, blurs)
    if still:   # marks / photos animate in — 1.5 s baad ka frame lo taake poore dikhen
        g = g[:-3] + ',trim=start=1.5[v]'
    cmd += ['-filter_complex', g, '-map', '[v]']
    if still:
        cmd += ['-frames:v', '1', '-q:v', '2', out]
    else:
        cmd += ['-map', '0:a:0', '-af', 'asetpts=PTS-STARTPTS,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000', *h264_args(), '-r', str(FPS),
                *AUD, '-t', f'{d:.3f}', '-movflags', '+faststart', out + '.tmp.mp4']
    enc(cmd, out if still else out + '.tmp.mp4')
    if not still:
        os.replace(out + '.tmp.mp4', out)
    os.remove(assf)


def card_png(T, src, at, label, title, path, crop=''):
    W, H = T['size']; c = T['card']
    fr = path + '.frame.jpg'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{at:.2f}', '-i', src, *(['-vf', f'crop={crop}'] if crop else []), '-frames:v', '1', fr], capture_output=True)
    if os.path.exists(fr):
        im = Image.open(fr).convert('RGB').resize((W, H)).filter(ImageFilter.GaussianBlur(18))
        im = Image.blend(im, Image.new('RGB', (W, H), (0, 0, 0)), 0.62); os.remove(fr)
    else:
        im = Image.new('RGB', (W, H), (8, 8, 10))
    d = ImageDraw.Draw(im); acc = rgb(c['accent'])
    tf = pil_font(c['font'], c['size']); lines = wrap(d, title.upper(), tf, W * 0.8)[:3]
    lh = int(c['size'] * 1.12); y = (H - lh * len(lines)) // 2
    if label:
        lf = pil_font('mono', 40); lw = d.textlength(label, font=lf)
        d.text(((W - lw) / 2, y - 90), label, font=lf, fill=acc)
    for ln in lines:
        d.text(((W - d.textlength(ln, font=tf)) / 2, y), ln, font=tf, fill=rgb(c['color'])); y += lh
    d.rectangle([W / 2 - 90, y + 30, W / 2 + 90, y + 38], fill=acc)
    im.save(path)


def render_card(T, png, vo, out, ass_text=None, min_d=None):
    if os.path.exists(out):
        return
    d = max(min_d or T['card']['min'], (dur(vo) + 0.8) if vo else 0)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-t', f'{d:.3f}', '-i', png]
    if vo:
        cmd += ['-i', vo, '-filter_complex', f'[1:a]loudnorm=I=-16:TP=-1.5,aresample=48000,adelay=300|300,apad[a]', '-map', '0:v', '-map', '[a]']
    else:
        cmd += ['-f', 'lavfi', '-t', f'{d:.3f}', '-i', 'anullsrc=r=48000:cl=stereo', '-map', '0:v', '-map', '1:a']
    vf = f'fps={FPS},format=yuv420p'
    if ass_text:
        open(out + '.ass', 'w', encoding='utf-8').write(ass_text)
        vf += f",subtitles=f={ass_path(out + '.ass')}:fontsdir={ass_path(os.path.join(ASSETS, 'fonts'))}"
    cmd += ['-vf', vf, *h264_args(), '-r', str(FPS), *AUD, '-t', f'{d:.3f}', out + '.tmp.mp4']
    enc(cmd, out + '.tmp.mp4'); os.replace(out + '.tmp.mp4', out)


def h(*a):
    return hashlib.sha1(json.dumps(a, sort_keys=True, default=str).encode()).hexdigest()[:10]


# ---------------------------------------------------------------- main
if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('project'); ap.add_argument('--template', default='B01')
    ap.add_argument('--preview', type=float, help='sirf itne seconds ki body (jaldi check)')
    ap.add_argument('--still', type=float, help='source ke is second ka 1 frame jpg (template look)')
    ap.add_argument('--src', help='--still kis source ka (default: pehli)')
    ap.add_argument('--no-hook', action='store_true')
    a = ap.parse_args()
    need_ffmpeg()
    from common import sources, save_json, video_size, cfg
    d = proj_dir(a.project)
    SRC = {s['id']: s for s in sources(d) if os.path.exists(s['file'])}
    if not SRC:
        sys.exit('❌ koi source nahi — pehle fetch.py')
    E = load_json(os.path.join(d, 'edit.json'))
    first = E['parts'][0]['src'] if E.get('parts') else next(iter(SRC))
    sid_of = lambda x: (x or {}).get('src') or first
    for p in E.get('parts', []):
        if p['src'] not in SRC:
            sys.exit(f"❌ edit.json part '{p['src']}' ki source file nahi (fetch.py --list dekho)")
    WORDS = {k: [w for x in load_json(s['tx'], default=[]) for w in x['w']] for k, s in SRC.items()}
    tj = load_template(a.template)
    T = merge(DEF, {k: v for k, v in tj.items() if k not in ('dir', 'id', 'name', 'about')})
    W, H = T['size']
    T['box'] = T['box'] or [0, 0, W, H]
    if cfg().get('CHANNEL_NAME') and not T['chrome_opts'].get('watermark'):
        T['chrome_opts']['watermark'] = cfg()['CHANNEL_NAME']
    cj = os.path.join(d, 'out', 'crops.json'); os.makedirs(os.path.dirname(cj), exist_ok=True)
    CR = load_json(cj, default={})
    for k, s in SRC.items():
        if k not in CR:
            CR[k] = '' if s.get('audio_only') else detect_crop(s['file'], dur(s['file']))
            if CR[k]:
                print(f'{k}: black bars hata rahe hain (crop {CR[k]})')
    save_json(CR, cj)
    extras.pil_font, extras.wrap = pil_font, wrap
    di.pil_font, di.wrap = pil_font, wrap
    di.SRCMAP = {k: (v['file'], CR.get(k, '')) for k, v in SRC.items()}
    T['features'] = list(T.get('features') or [])
    if 'people' in T['features'] and E.get('people'):      # naam + photo tag jab banday ka zikr ho (Dr Insanity)
        E['photos'] = (E.get('photos') or []) + [dict(p, caption=p.get('name', ''), side=p.get('side', 'left')) for p in E['people']]
        if 'photos' not in T['features']:
            T['features'].append('photos')
    bx_, by_, bw_, bh_ = T['box']
    def disp(k):
        sw0, sh0 = (map(int, CR[k].split(':')[:2]) if CR[k] else video_size(SRC[k]['file']))
        sc = min(bw_ / sw0, bh_ / sh0)
        return (bx_ + (bw_ - sw0 * sc) / 2, by_ + (bh_ - sh0 * sc) / 2, sw0 * sc, sh0 * sc)
    FE = extras.feats(T)
    outd = os.path.join(d, 'out'); parts = os.path.join(outd, 'parts'); os.makedirs(parts, exist_ok=True)
    tkey = h(T, E.get('facts'), E.get('title_card'), CR)
    chrome = None
    if T['chrome'] != 'none' or T['chrome_opts'].get('watermark'):
        chrome = os.path.join(parts, f'chrome_{tkey}.png'); draw_chrome(T, E, chrome)

    def only(k, key):
        return {key: [m for m in (E.get(key) or []) if sid_of(m) == k]}

    def blurs_for(k, s, e):
        out = []
        for b in E.get('blur') or []:
            if sid_of(b) != k:
                continue
            a0 = b.get('at', 0) - s; b0 = a0 + b.get('dur', 1e6)
            if b0 > 0 and a0 < e - s:
                out.append((max(0, a0), min(e - s, b0), b['x'], b['y'], b['w'], b['h']))
        return out

    def piece_ass(k, s, e, hook_text=None, tag=''):
        txt = ass_header(T) + ''.join(caption_events(T, WORDS[k], s, e))
        if hook_text:
            txt += ev(0.2, e - s, 'Hook', '{\\fad(250,0)}' + esc(hook_text.upper()), 1)
        txt += extras.mark_events(T, only(k, 'marks'), s, e, disp(k), ev, esc, ass_col)
        if T['tag'] and tag:
            txt += ev(0, e - s, 'Tag', esc(tag.replace('THE ', '')), 2)
        if 'actualtag' in FE and not hook_text:                 # [ACTUAL RECORDING] chhota tag (Dr Insanity)
            txt += ev(0, e - s, 'Hook', '{\\an1\\pos(36,%d)\\fs30\\bord2\\shad0\\1c&HE6E6E6&}[ACTUAL %s]'
                      % (T['size'][1] - 34, 'RECORDING' if SRC[k].get('audio_only') else 'FOOTAGE'), 2)
        if T['clock'] and not SRC[k].get('audio_only'):
            for j in range(int(e - s) + 1):
                cs = int(T['clock_start'] + s + j)
                ck = f'{cs // 3600 % 24:02d}:{cs % 3600 // 60:02d}:{cs % 60:02d}'
                txt += ev(j, j + 1, 'Clock', (T['clock_date'] + ' ' + ck).strip(), 2)
        return txt

    if a.still is not None:
        k = a.src or first
        out = os.path.join(outd, 'STILL.jpg')
        if os.path.exists(out):
            os.remove(out)
        c = T['caption']; sample = 'Sir, step out of the car right now'
        sample = sample.upper() if c['upper'] else sample
        if c['mode'] == 'pop':
            w = sample.split(); w[2] = '{\\c%s}%s{\\c%s}' % (ass_col(c['hl']), w[2], ass_col(c['color'])); sample = ' '.join(w)
        sa = ass_header(T) + ev(0, 6, 'Cap', sample)
        if T['clock']:
            sa += ev(0, 6, 'Clock', (T['clock_date'] + ' 21:14:07').strip(), 2)
        if T['tag']:
            sa += ev(0, 6, 'Tag', esc(SRC[k].get('label', 'BODYCAM').replace('THE ', '')), 2)
        ov = []
        if 'marks' in FE:
            sa += extras.mark_events(T, {'marks': [{'at': a.still, 'dur': 6, 'type': 'circle', 'x': 0.5, 'y': 0.55, 'r': 0.07, 'text': 'THE SUSPECT'}]},
                                     a.still, a.still + 6, disp(k), ev, esc, ass_col)
        if 'photos' in FE:
            ov = [(p, 0, 6, x, y) for p, _, _, x, y in extras.photo_overlays(T, {'photos': [{'at': a.still, 'frame': a.still, 'caption': 'THE EVIDENCE'}]},
                                                                         SRC[k]['file'], a.still, a.still + 6, CR[k], parts, d)]
        render_src_piece(T, SRC[k]['file'], a.still, a.still + 6, sa, chrome, out, still=True, overlays=ov, crop=CR[k],
                         blurs=blurs_for(k, a.still, a.still + 6))
        print('✅', out); sys.exit()

    FD = ass_path(os.path.join(ASSETS, 'fonts'))

    def scene_job(S, vof, out):
        """Dr Insanity scenes (di.py): aerial / desktop / board / news / timejump."""
        t = S['type']; png = out + '.png'; k = sid_of(S); sf = SRC[k]['file'] if k in SRC else None; cr = CR.get(k, '')
        A = S.get('audio'); audio = None; assf = None
        d_ = S.get('dur', 6.0 if t != 'timejump' else 3.5)
        if A:
            ak = A['src']
            if ak not in SRC:
                raise RuntimeError(f"scene audio source '{ak}' nahi mili")
            audio = (SRC[ak]['file'], A['s'], A['e']); d_ = A['e'] - A['s']
            assf = out + '.ass'
            open(assf, 'w', encoding='utf-8').write(ass_header(T) + ''.join(caption_events(T, WORDS[ak], A['s'], A['e'])))
        elif vof:
            d_ = max(d_, dur(vof) + 0.8)
        if t == 'aerial':
            di.aerial_png(T, S, png, extras.map_png, out)
            if S.get('photo'):
                im = Image.open(png).convert('RGBA'); c = di.person_card(d, S['photo'], S.get('name', ''), w=300, src_file=sf, crop=cr)
                im.alpha_composite(c, (im.width - c.width - 60, 60)); im.convert('RGB').save(png)
        elif t == 'desktop':
            di.desktop_png(T, S, d, png, sf, cr)
        elif t == 'board':
            di.board_png(T, S, d, png, sf, cr)
        elif t == 'news':
            di.news_png(T, S, d, png, sf, cr)
        elif t == 'timejump':
            di.timejump_png(T, S, png)
        di.render_scene(T, png, out, d_, h264_args, AUD, ass_path(assf) if assf else None, FD, audio=audio, vo=None if audio else vof,
                        wave=bool(audio), push=t != 'timejump')
        for f in (png, assf):
            if f and os.path.exists(f):
                os.remove(f)

    # ---- piece list: hook -> map -> title/intro -> [section card -> (chapter / case cards) + source pieces] per part
    plan = []
    hk = E.get('hook') or {}
    if 'highlights' in FE and not a.no_hook and not a.preview and (E.get('highlights') or E.get('cold_open')):
        plan.append(('highlights', (), None))    # shuru ke 10-15 s: sab se zabardast lamhe, tez cuts + bade lafz (dipro.py)
    CO = [c for c in (E.get('cold_open') or []) if c.get('e', 0) > c.get('s', 0)] if 'coldopen' in FE else []
    if CO and not a.no_hook:                       # Dr Insanity: 4-8 sab se zabardast lines -> channel naam sting
        for c in CO:
            plan.append(('src', (sid_of(c), c['s'], c['e'], c.get('text', ''), ''), c['e'] - c['s']))
        plan.append(('sting', (cfg().get('CHANNEL_NAME') or E.get('title_card') or 'THE FULL CASE',), None))
        if not cfg().get('CHANNEL_NAME') and not os.path.exists(os.path.join(d, 'vo', 'intro.mp3')):
            E['title_card'] = None                      # sting ne hi title dikha diya — dobara nahi
    elif not a.no_hook and hk.get('e', 0) > hk.get('s', 0):
        plan.append(('src', (sid_of(hk), hk['s'], hk['e'], hk.get('text', ''), ''), hk['e'] - hk['s']))
    if 'map' in FE and E.get('map'):
        plan.append(('map', (E['map'],), None))
    vo_dir = os.path.join(d, 'vo')
    def vo(name):
        p = os.path.join(vo_dir, name + '.mp3'); return p if os.path.exists(p) else None
    if E.get('title_card') or vo('intro'):
        plan.append(('card', (sid_of(hk), hk.get('e', 0), '', E.get('title_card') or 'THE FULL CASE', vo('intro')), None))
    SC = [dict(x, n=i + 1) for i, x in enumerate(E.get('scenes') or []) if x.get('type') in FE]
    skipped = sorted({x.get('type') for x in E.get('scenes') or []} - FE)
    if skipped:
        print(f'ℹ️  template {tj["id"]} mein ye scenes nahi: {", ".join(map(str, skipped))} (doosra DI template try karo)')
    for x in SC:
        if x.get('pos') == 'intro':
            plan.append(('scene', (x, vo(f'sc{x["n"]:02d}')), None))
    chn = 0; body = 0.0; multi = len(E['parts']) > 1
    for pi, P in enumerate(E['parts']):
        k = P['src']
        if a.preview and body >= a.preview:
            break
        if multi or P.get('vo'):
            plan.append(('card', (k, P['keep'][0][0] if P['keep'] else 0, f'PART {pi + 1}', P['label'], vo(f'part{pi + 1:02d}')), None))
        chaps = sorted([dict(c, kind='chapter') for c in E.get('chapters', []) if sid_of(c) == k] +
                       ([dict(c, kind='case') for c in E.get('case_cards', []) if sid_of(c) == k] if 'casecards' in FE else []) +
                       [dict(c, kind='scene') for c in SC if c.get('pos') not in ('intro', 'end') and sid_of(c) == k and 'at' in c],
                       key=lambda c: c['at'])
        lo = min((x[0] for x in P['keep']), default=0) - 0.01; hi = max((x[1] for x in P['keep']), default=0)
        chaps = [c for c in chaps if lo <= c['at'] < hi]; ci = 0          # same source do parts mein ho to scene dobara na aaye
        for s, e in P['keep']:
            cuts = [s] + [c['at'] for c in chaps if s < c['at'] < e - 2] + [e]
            for j in range(len(cuts) - 1):
                ps, pe = cuts[j], cuts[j + 1]
                while ci < len(chaps) and chaps[ci]['at'] <= ps + 0.01:
                    c = chaps[ci]
                    if c['kind'] == 'case':
                        plan.append(('case', (k, c['at'], c.get('title', 'CASE DETAILS'), c.get('lines', [])), None))
                    elif c['kind'] == 'scene':
                        plan.append(('scene', (c, vo(f'sc{c["n"]:02d}')), None))
                    else:
                        chn += 1
                        lab = f"{T['card']['label']} {chn}" if T['card']['label'] else ''
                        plan.append(('card', (k, c['at'], lab, c['title'], vo(f'ch{chn:02d}')), None))
                    ci += 1
                if a.preview and body >= a.preview:
                    break
                if a.preview:
                    pe = min(pe, ps + a.preview - body)
                if pe - ps >= 0.4:
                    plan.append(('src', (k, ps, pe, None, P['label']), pe - ps)); body += pe - ps
            if a.preview and body >= a.preview:
                break
    if not a.preview:
        for x in SC:
            if x.get('pos') == 'end':                       # time-jump / akhbar / sazaa — aakhir mein
                plan.append(('scene', (x, vo(f'sc{x["n"]:02d}')), None))
    if vo('outro') and not a.preview and E['parts'] and E['parts'][-1]['keep']:    # narrator ka aakhri context (competitors jaisa)
        LP = E['parts'][-1]
        plan.append(('card', (LP['src'], LP['keep'][-1][1] - 1, '', E.get('outro_title') or 'WHAT HAPPENED NEXT', vo('outro')), None))

    jobs = []
    for i, (kind, args, _) in enumerate(plan):
        if kind == 'src':
            k, s, e, ht, tag = args; at = piece_ass(k, s, e, ht, tag)
            ov = extras.photo_overlays(T, only(k, 'photos'), SRC[k]['file'], s, e, CR[k], parts, d)
            bl = blurs_for(k, s, e)
            out = os.path.join(parts, f'{i:04d}_{h(tkey, k, s, e, at, [o[1:] for o in ov], only(k, "photos"), bl)}.mp4')
            jobs.append((out, lambda k=k, s=s, e=e, at=at, out=out, ov=ov, bl=bl:
                         render_src_piece(T, SRC[k]['file'], s, e, at, chrome, out, overlays=ov, crop=CR[k], blurs=bl)))
        elif kind == 'map':
            out = os.path.join(parts, f'{i:04d}_map_{h(tkey, args[0])}.mp4')
            def job(M=args[0], out=out):
                png = out + '.png'; extras.map_png(T, M, png)
                render_card(T, png, None, out, extras.map_pin_ass(T, ass_header(T), ev), min_d=5.0); os.remove(png)
            jobs.append((out, job))
        elif kind == 'sting':
            out = os.path.join(parts, f'{i:04d}_sting_{h(tkey, args)}.mp4')
            def job(name=args[0], out=out):
                png = out + '.png'; di.sting_png(T, name, png)
                di.render_scene(T, png, out, 2.6, h264_args, AUD, push=False); os.remove(png)
            jobs.append((out, job))
        elif kind == 'scene':
            S, vof = args
            vk = h(open(vof, 'rb').read()) if vof else ''
            out = os.path.join(parts, f'{i:04d}_scene_{h(tkey, S, vk)}.mp4')
            jobs.append((out, lambda S=S, vof=vof, out=out: scene_job(S, vof, out)))
        elif kind == 'highlights':
            out = os.path.join(parts, f'{i:04d}_hl_{h(tkey, E.get("highlights"), E.get("cold_open"), E.get("captions"))}.mp4')
            def job(out=out):
                raw = out + '.raw.mp4'
                r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dipro.py'), a.project,
                                    '--highlights', '--out', raw, '--size', f'{W}x{H}'], capture_output=True, text=True)
                if r.returncode != 0 or not os.path.exists(raw):
                    raise RuntimeError(f'highlights (dipro.py) fail:\n{(r.stdout + r.stderr)[-700:]}')
                enc(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-vf', f'fps={FPS},format=yuv420p', *h264_args(), *AUD, out], out); os.remove(raw)
            jobs.append((out, job))
        elif kind == 'case':
            k, at, title, lines = args
            out = os.path.join(parts, f'{i:04d}_case_{h(tkey, k, at, title, lines)}.mp4')
            def job(k=k, at=at, title=title, lines=lines, out=out):
                png = out + '.png'; card_png(T, SRC[k]['file'], at, '', '', png, CR[k]); extras.casecard_png(T, png, title, lines, png)
                render_card(T, png, None, out, min_d=4.0 + 0.6 * len(lines)); os.remove(png)
            jobs.append((out, job))
        else:
            k, at, lab, title, vof = args
            vk = h(open(vof, 'rb').read()) if vof else ''
            out = os.path.join(parts, f'{i:04d}_card_{h(tkey, k, at, lab, title, vk)}.mp4')
            def job(k=k, at=at, lab=lab, title=title, vof=vof, out=out):
                png = out + '.png'; card_png(T, SRC[k]['file'], at, lab, title, png, CR[k]); render_card(T, png, vof, out); os.remove(png)
            jobs.append((out, job))
    print(f'template {tj["id"]} | {len(E["parts"])} parts | {len(jobs)} pieces | body {fmt_t(body)}', flush=True)
    workers = 2 if sys.platform == 'darwin' else max(1, (os.cpu_count() or 4) // 4)
    done = [0]
    def run(j):
        j[1](); done[0] += 1
        if done[0] % 10 == 0 or done[0] == len(jobs):
            print(f'  {done[0]}/{len(jobs)} pieces', flush=True)
    with ThreadPoolExecutor(workers) as ex:
        for f in [ex.submit(run, j) for j in jobs]:
            try:
                f.result()
            except RuntimeError as err:
                sys.exit(f'❌ {err}')
    keep = {os.path.basename(o) for o, _ in jobs}
    for f in os.listdir(parts):
        if f.endswith('.mp4') and f not in keep:
            os.remove(os.path.join(parts, f))
    lst = os.path.join(outd, 'list.txt')
    with open(lst, 'w', encoding='utf-8') as f:
        for o, _ in jobs:
            f.write(f"file '{cat_path(o)}'\n")
    final = os.path.join(outd, 'PREVIEW.mp4' if a.preview else 'FINAL.mp4')
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy',
                        '-movflags', '+faststart', final], capture_output=True, text=True)
    expect = sum(dur(o) for o, _ in jobs); got = dur(final)
    if r.returncode != 0 or abs(got - expect) > 2 or not has_audio(final):
        sys.exit(f'❌ final join galat: expected {fmt_t(expect)}, got {fmt_t(got)}\n{r.stderr[-500:]}')
    tl, t = [], 0.0
    for (o, _), (kind, args, _) in zip(jobs, plan):
        if kind == 'card' and args[3]:
            tl.append({'at': round(t, 1), 'title': args[3], 'label': args[2]})
        t += dur(o)
    save_json({'template': tj['id'], 'length': round(got, 1), 'preview': bool(a.preview), 'chapters': tl,
               'sources': [{'id': k, 'kind': s['kind'], 'title': s.get('title'), 'channel': s.get('channel'), 'url': s.get('url')}
                           for k, s in SRC.items()]}, os.path.join(outd, 'timeline.json'))
    print(f'✅ {final}  ({fmt_t(got)}, original audio + captions, template {tj["id"]})')
    if not a.preview:
        print('NEXT: python3 studio/tools/thumbnail.py', a.project, '&& python3 studio/tools/metadata.py', a.project)
