#!/usr/bin/env python3
"""DI Pro — Dr Insanity LEVEL video (Remotion): highlights -> sting -> 3D satellite aerial -> asli 911 waveform map par ->
footage + speaker captions -> freeze frame + laal circle -> evidence table (polaroids + phone) -> time-jump -> akhbar + sazaa stamp.
Narration (commentary) har scene par, har lafz ke saath captions. Caption ka style student khud chunta hai.

  python3 studio/tools/dipro.py <project> --draft            # edit.json se "story" ka draft (phir Claude parh kar theek kare)
  python3 studio/tools/dipro.py <project> --still 30         # 30s par 1 frame -> out/DIPRO_STILL.jpg
  python3 studio/tools/dipro.py <project> --preview 60       # pehle 60s -> out/DIPRO_PREVIEW.mp4
  python3 studio/tools/dipro.py <project>                    # poori -> out/DIPRO.mp4
  python3 studio/tools/dipro.py <project> --captions yellow  # caption style badlo (edit.json "captions" mein save)
  python3 studio/tools/dipro.py --captions                   # sab caption styles ki list
  python3 studio/tools/dipro.py <project> --highlights --out x.mp4 --size 1920x1080   # sirf highlights (build.py khud chalata hai)

Pehli dafa Node.js chahiye (https://nodejs.org LTS) — npm packages ye tool khud install karta hai (studio/remotion).
Asli awaaz kabhi mute nahi. Music nahi. Facts / headline / tareekh sirf scraped (edit.json) — kuch khud se nahi.
"""
import argparse, glob, hashlib, json, os, platform, re, shutil, subprocess, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import proj_dir, load_json, save_json, dur, need_ffmpeg, cfg, sources, STUDIO, ASSETS, fmt_t

REM = os.path.join(STUDIO, 'remotion')
FPS = 30
C = cfg()

# ---------------------------------------------------------------- caption styles (student chunta hai)
CAPS = {
    'box':        dict(font='Inter', size=46, color='#FFFFFF', active=None, dim=0.35, bg='rgba(6,8,12,0.72)', stroke=0, y=0.86, upper=False, words=6, pop=False, shadow=False),
    'yellow':     dict(font='Inter', size=54, color='#FFFFFF', active='#FFD400', dim=1, bg='', stroke=4, y=0.84, upper=False, words=5, pop=True, shadow=True),
    'bold':       dict(font='Anton', size=72, color='#FFFFFF', active='#FFD400', dim=1, bg='', stroke=5, y=0.80, upper=True, words=3, pop=True, shadow=True),
    'red':        dict(font='Anton', size=64, color='#FFFFFF', active='#E8202A', dim=1, bg='', stroke=5, y=0.82, upper=True, words=4, pop=True, shadow=True),
    'green':      dict(font='Inter', size=52, color='#FFFFFF', active='#39FF14', dim=1, bg='', stroke=4, y=0.85, upper=False, words=5, pop=True, shadow=True),
    'minimal':    dict(font='Inter', size=40, color='#FFFFFF', active=None, dim=1, bg='', stroke=0, y=0.88, upper=False, words=8, pop=False, shadow=True),
    'typewriter': dict(font='Courier', size=42, color='#FFFFFF', active=None, dim=0, bg='rgba(0,0,0,0.78)', stroke=0, y=0.86, upper=False, words=6, pop=False, shadow=False),
    'yellowbox':  dict(font='Inter', size=46, color='#FFD400', active='#FFFFFF', dim=1, bg='rgba(0,0,0,0.85)', stroke=0, y=0.86, upper=False, words=6, pop=False, shadow=False),
    'upper':      dict(font='Inter', size=48, color='#FFFFFF', active='#3FE6FF', dim=0.5, bg='rgba(6,8,12,0.6)', stroke=0, y=0.86, upper=True, words=5, pop=False, shadow=False),
    'serif':      dict(font='Playfair', size=50, color='#FFFFFF', active='#FFD400', dim=1, bg='', stroke=3, y=0.85, upper=False, words=6, pop=False, shadow=True),
}
CAP_ABOUT = {
    'box': 'Dr Insanity jaisa dark box (default)', 'yellow': 'safed lafz, jo bola ja raha woh PEELA + pop',
    'bold': 'Anton CAPS, 3 lafz, peela + pop (shorts jaisa)', 'red': 'Anton CAPS, bolta lafz LAAL', 'green': 'neon hara highlight',
    'minimal': 'saada safed + saaya, koi box nahi', 'typewriter': 'Courier, lafz bolte hi type hote hain', 'yellowbox': 'kaale box mein PEELE lafz',
    'upper': 'CAPS + cyan highlight, halka box', 'serif': 'Playfair serif, documentary feel',
}
FONTS = {'inter': 'Inter', 'anton': 'Anton', 'courier': 'Courier', 'playfair': 'Playfair', 'sans': 'Inter', 'bold': 'Anton', 'mono': 'Courier', 'serif': 'Playfair'}


def cap_style(E, override=None):
    c = dict(E.get('captions') or {})
    name = override or c.get('style') or 'box'
    if name not in CAPS:
        sys.exit(f'❌ caption style "{name}" nahi hai. Ye hain: {", ".join(CAPS)}')
    st = dict(CAPS[name])
    for k in ('size', 'color', 'active', 'dim', 'bg', 'stroke', 'y', 'upper', 'words', 'pop', 'shadow'):
        if k in c and not override:
            st[k] = c[k]
    if c.get('font') and not override:
        st['font'] = FONTS.get(str(c['font']).lower(), 'Inter')
    return st


# ---------------------------------------------------------------- helpers
def sh(cmd, what):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f'❌ {what} fail:\n{(r.stderr or r.stdout)[-900:]}')
    return r


def hid(*a):
    return hashlib.sha1(json.dumps(a, sort_keys=True, default=str).encode()).hexdigest()[:10]


def clean_words(ws, fix):
    out = []
    for s, e, w in ws:
        w = w.strip()
        if not w:
            continue
        w = fix.get(w, fix.get(w.strip('.,?!'), w)) if fix else w
        if w:
            out.append([round(s, 2), round(e, 2), w])
    return out


class Build:
    def __init__(self, d, E, size=(1920, 1080)):
        self.d, self.E = d, E
        self.W, self.H = size
        self.SRC = {s['id']: s for s in sources(d) if os.path.exists(s['file'])}
        self.CR = load_json(os.path.join(d, 'out', 'crops.json'), default={})
        self.A = os.path.join(d, 'out', 'dipro'); os.makedirs(self.A, exist_ok=True)
        for f in glob.glob(os.path.join(ASSETS, 'fonts', '*.ttf')):
            dst = os.path.join(self.A, os.path.basename(f))
            if not os.path.exists(dst):
                shutil.copy(f, dst)
        self.words = {}
        self.fix = E.get('caption_fix') or {}
        self.TX = {}
        self._wm = None
        self.prov = C.get('VOICE_PROVIDER') or 'edge'

    def src(self, k):
        if k not in self.SRC:
            sys.exit(f'❌ story mein source "{k}" hai par file nahi (fetch.py --list dekho)')
        return self.SRC[k]

    def tx(self, k):
        if k not in self.TX:
            self.TX[k] = [w for x in load_json(self.SRC[k]['tx'], default=[]) for w in x['w']]
        return self.TX[k]

    def clip_words(self, k, s, e):
        return clean_words([[w[0] - s, w[1] - s, w[2]] for w in self.tx(k) if s - 0.05 <= w[0] < e], self.fix)

    def blur_filters(self, k, s, e):
        fl = []
        for b in self.E.get('blur') or []:
            if (b.get('src') or '') != k:
                continue
            a0 = b.get('at', 0) - s; b0 = a0 + b.get('dur', 1e6)
            if b0 > 0 and a0 < e - s:
                fl.append((max(0, a0), min(e - s, b0), b['x'], b['y'], b['w'], b['h']))
        return fl

    def vf(self, k, s, e):
        crop = self.CR.get(k) or ''
        f = [f'crop={crop}'] if crop else []
        f.append(f'scale={self.W}:{self.H}:force_original_aspect_ratio=decrease,pad={self.W}:{self.H}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={FPS}')
        chain = ','.join(f)
        bl = self.blur_filters(k, s, e)
        if not bl:
            return ['-vf', chain]
        g = f'[0:v]{chain}[b0]'; cur = 'b0'
        for i, (t0, t1, x, y, w, h) in enumerate(bl):
            X, Y, Wd, Hd = int(x * self.W), int(y * self.H), max(8, int(w * self.W)), max(8, int(h * self.H))
            g += (f';[{cur}]split[m{i}][c{i}];[c{i}]crop={Wd}:{Hd}:{X}:{Y},boxblur=24:3[k{i}];'
                  f"[m{i}][k{i}]overlay={X}:{Y}:enable='between(t,{t0:.2f},{t1:.2f})'[b{i + 1}]")
            cur = f'b{i + 1}'
        return ['-filter_complex', g, '-map', f'[{cur}]', '-map', '0:a?']

    def clip(self, k, s, e, words=True):
        S = self.src(k)
        name = f'clip_{k}_{hid(k, s, e, self.W, self.H, self.CR.get(k), self.blur_filters(k, s, e))}.mp4'
        out = os.path.join(self.A, name)
        if not os.path.exists(out):
            if S.get('audio_only'):
                sys.exit(f'❌ "{k}" sirf awaaz hai — isay "call" scene mein lagao, footage/highlight mein nahi')
            sh(['ffmpeg', '-v', 'error', '-y', '-ss', f'{s:.3f}', '-t', f'{e - s:.3f}', '-i', S['file'], *self.vf(k, s, e),
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
                '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', out], f'clip {k} {s}-{e}')
        if words:
            self.words[name] = self.clip_words(k, s, e)
        return name

    def audio(self, k, s, e):
        S = self.src(k)
        name = f'aud_{k}_{hid(k, s, e)}.wav'
        out = os.path.join(self.A, name)
        if not os.path.exists(out):
            sh(['ffmpeg', '-v', 'error', '-y', '-ss', f'{s:.3f}', '-t', f'{e - s:.3f}', '-i', S['file'], '-vn',
                '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '48000', '-ac', '2', out], f'audio {k}')
        self.words[name] = self.clip_words(k, s, e)
        return name

    def frame(self, x):
        """{"src", "frame"} ya {"file": "photos/x.jpg"} -> jpg"""
        if isinstance(x, str):
            x = {'file': x}
        if x.get('file'):
            p = os.path.join(self.d, x['file'])
            if not os.path.exists(p):
                sys.exit(f'❌ photo nahi mili: {p}')
            name = f'img_{hid(x["file"], os.path.getmtime(p))}.jpg'
            out = os.path.join(self.A, name)
            if not os.path.exists(out):
                sh(['ffmpeg', '-v', 'error', '-y', '-i', p, '-vf', 'scale=1920:-2', '-q:v', '2', out], 'photo')
            return name
        k = x.get('src') or next(iter(self.SRC)); t = float(x.get('frame', x.get('at', 0)))
        name = f'frm_{k}_{hid(k, t, self.CR.get(k), self.blur_filters(k, t, t + 0.1))}.jpg'
        out = os.path.join(self.A, name)
        if not os.path.exists(out):
            vf = self.vf(k, t, t + 0.1)
            if vf[0] == '-filter_complex':
                vf = ['-filter_complex', vf[1], '-map', vf[3]]
            sh(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', self.src(k)['file'], *vf, '-frames:v', '1', '-q:v', '2', out], f'frame {k}@{t}')
        return name

    def sat(self, x, zoom):
        import extras
        lat, lon = x.get('lat'), x.get('lon')
        if lat is None:
            if not x.get('place'):
                sys.exit('❌ aerial / call scene ko "place" ya "lat"/"lon" chahiye')
            g = extras.geocode(x['place'])
            if not g:
                sys.exit(f'❌ jagah nahi mili: {x["place"]} (lat/lon do)')
            lat, lon = g
        name = f'sat_{hid(round(lat, 5), round(lon, 5), zoom)}.jpg'
        out = os.path.join(self.A, name)
        if not os.path.exists(out):
            print(f'  satellite {lat:.4f},{lon:.4f} z{zoom} ...', flush=True)
            png = out + '.png'
            extras.map_png({'size': (3840, 2160)}, {'lat': lat, 'lon': lon, 'zoom': zoom, 'natural': True}, png)
            sh(['ffmpeg', '-v', 'error', '-y', '-i', png, '-q:v', '3', out], 'satellite'); os.remove(png)
        return name

    def whisper(self):
        if self._wm is None:
            try:
                from faster_whisper import WhisperModel
            except ImportError:
                sys.exit('❌ faster-whisper nahi hai: pip3 install -U faster-whisper')
            self._wm = WhisperModel('base.en', device='cpu', compute_type='int8')
        return self._wm

    def vo(self, text):
        """narration line -> wav + lafz ki timing (script ke asli lafz, whisper ka waqt)"""
        import voice
        text = ' '.join(text.split())
        name = f'vo_{hid(self.prov, C.get("EDGE_VOICE"), C.get("AI33_VOICE"), text)}.wav'
        out = os.path.join(self.A, name); wj = out + '.words.json'
        if not os.path.exists(out):
            mp3 = out + '.mp3'
            voice.speak(self.prov, text, mp3)
            sh(['ffmpeg', '-v', 'error', '-y', '-i', mp3, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '48000', '-ac', '2', out], 'vo'); os.remove(mp3)
        if not os.path.exists(wj):
            segs, _ = self.whisper().transcribe(out, word_timestamps=True, language='en')
            ww = [[w.start, w.end, w.word.strip()] for s in segs for w in s.words]
            toks = text.split()
            if len(toks) == len(ww):                     # script ke lafz (spelling sahi) + whisper ka waqt
                ww = [[a[0], a[1], t] for a, t in zip(ww, toks)]
            elif ww:                                     # ginti alag: script ke lafz barabar phaila do
                t0, t1 = ww[0][0], ww[-1][1]; n = len(toks); step = (t1 - t0) / max(1, n)
                ww = [[t0 + i * step, t0 + (i + 1) * step - 0.02, t] for i, t in enumerate(toks)]
            save_json(ww, wj)
        self.words[name] = clean_words(load_json(wj), {})
        return name, dur(out)


# ---------------------------------------------------------------- story -> props
AER = [((0.85, 1.15), (-14, 6), 50), ((0.9, 1.3), (8, -6), 46), ((1.25, 1.45), (-4, 2), 52), ((1.0, 1.25), (10, -4), 48)]


def beat_vo(B, x, b, min_d=3.0):
    if x.get('vo'):
        n, dv = B.vo(x['vo'])
        b['vo'], b['voAt'] = n, x.get('vo_at', 0.4)
        b['dur'] = max(b.get('dur', 0), x.get('dur', 0), b['voAt'] + dv + 0.8, min_d)
    else:
        b['dur'] = max(b.get('dur', 0), x.get('dur', 0), min_d)
    return b


def quote(B, k, s, e, n=8):
    ws = [w[2] for w in B.clip_words(k, s, e)]
    q = ' '.join(ws[:n]).upper()
    return re.sub(r'[,.]+$', '', q) + ('…' if len(ws) > n else '')


def make_items(B, story, only=None):
    items = []; ai = 0
    for i, x in enumerate(story):
        t = x.get('type')
        if only and t not in only:
            continue
        try:
            if t == 'highlight':
                s, e = float(x['s']), float(x['e'])
                txt = x.get('text') or quote(B, x['src'], s, e)
                items.append({'type': t, 'dur': e - s, 'clip': B.clip(x['src'], s, e, words=False), 'text': txt,
                              'hot': x.get('hot') or [], 'tag': x.get('tag', 'ACTUAL FOOTAGE')})
            elif t == 'sting':
                items.append({'type': t, 'dur': x.get('dur', 2.4), 'text': (x.get('text') or C.get('CHANNEL_NAME') or 'CASE FILES').upper()})
            elif t in ('aerial', 'call'):
                z, r, tilt = AER[ai % len(AER)]; ai += 1
                b = {'type': t, 'img': B.sat(x, int(x.get('zoom', 14 if t == 'aerial' else 17))), 'zoom': x.get('cam_zoom', list(z)),
                     'rot': x.get('cam_rot', list(r)), 'tilt': x.get('tilt', tilt), 'big': x.get('time', ''), 'small': x.get('label', '')}
                if t == 'aerial':
                    if x.get('bolo'):
                        b['bolo'] = x['bolo']
                    if x.get('card'):
                        cd = x['card']; b['card'] = {'img': B.frame(cd) if (cd.get('frame') is not None or cd.get('file')) else None,
                                                     'title': cd.get('title', ''), 'sub': cd.get('sub', ''), 'at': cd.get('at', 3.5)}
                    items.append(beat_vo(B, x, b, 5.0))
                else:
                    s, e = float(x['s']), float(x['e'])
                    b['audio'] = B.audio(x['src'], s, e); b['dur'] = e - s
                    b['title'] = x.get('title', '911 CALL'); b['caller'] = x.get('caller', '')
                    if x.get('dispatcher') is not None:
                        b['dispatcher'] = [[a - s, c - s] for a, c in x['dispatcher']]
                    else:                                   # auto: "911 / emergency / address" wali lines = dispatcher (cyan)
                        segs = load_json(B.src(x['src'])['tx'], default=[])
                        b['dispatcher'] = [[g['s'] - s, g['e'] - s] for g in segs if s <= g['s'] < e and
                                           re.search(r"\b911\b|emergency|what'?s the (address|location)|where are you|police,? what", g['t'], re.I)]
                    items.append(b)
            elif t == 'footage':
                s, e = float(x['s']), float(x['e'])
                b = {'type': t, 'dur': e - s, 'clip': B.clip(x['src'], s, e), 'tag': x.get('tag', 'ACTUAL FOOTAGE')}
                if x.get('name'):
                    b['name'] = x['name']; b['nameAt'] = x.get('name_at', 0.6)
                items.append(b)
            elif t == 'freeze':
                b = {'type': t, 'img': B.frame(x), 'x': x.get('x', 0.5), 'y': x.get('y', 0.5), 'r': x.get('r', 0.08),
                     'label': x.get('label', ''), 'tag': x.get('tag', f'FREEZE FRAME · {str(x.get("src", "")).upper()}')}
                items.append(beat_vo(B, x, b, 4.0))
            elif t == 'evidence':
                b = {'type': t, 'photos': [{'img': B.frame(p), 'caption': (p.get('caption', '') if isinstance(p, dict) else '')} for p in x.get('photos', [])[:6]]}
                if x.get('phone'):
                    ph = x['phone']; b['phone'] = B.clip(ph['src'], float(ph['s']), float(ph['e']), words=False)
                items.append(beat_vo(B, x, b, 6.0))
            elif t == 'desktop':
                b = {'type': t, 'img': B.frame(x['photo']) if x.get('photo') else None, 'lines': x.get('lines', []),
                     'title': x.get('title', 'CASE NOTES'), 'file_name': x.get('file_name', '')}
                items.append(beat_vo(B, x, b, 4.0 + 1.0 * len(b['lines'])))
            elif t == 'timejump':
                items.append({'type': t, 'dur': x.get('dur', 2.6), 'text': x.get('text', ''), 'sub': x.get('sub', '')})
            elif t == 'news':
                b = {'type': t, 'paper': x['paper'], 'date': x.get('date', ''), 'headline': x['headline'],
                     'img': B.frame(x['photo']) if x.get('photo') else None, 'stamp': x.get('stamp', '')}
                items.append(beat_vo(B, x, b, 7.0))
                if b['stamp']:
                    b['stampAt'] = min(b['dur'] - 2.5, max(2.5, b['dur'] * 0.6))
            else:
                print(f'⚠️  story[{i}] type "{t}" nahi pata — skip')
        except KeyError as err:
            sys.exit(f'❌ story[{i}] ({t}) mein {err} chahiye')
    return items


def draft(E, B):
    """purani edit.json (cold_open / scenes / parts) -> story draft. Claude isay parh kar commentary + order theek kare."""
    st = []
    for c in (E.get('highlights') or E.get('cold_open') or [])[:4]:
        s = float(c['s']); e = min(float(c['e']), s + 3.6)
        st.append({'type': 'highlight', 'src': c['src'], 's': s, 'e': e, 'text': c.get('text') or quote(B, c['src'], s, e), 'hot': []})
    st.append({'type': 'sting'})
    sc = E.get('scenes') or []
    def scene(x):
        t = x.get('type')
        if t == 'aerial':
            o = {k: x[k] for k in ('place', 'lat', 'lon', 'zoom', 'time', 'label') if k in x}
            if x.get('audio'):
                return {'type': 'call', **o, 'src': x['audio']['src'], 's': x['audio']['s'], 'e': x['audio']['e'], 'caller': x.get('name', '')}
            return {'type': 'aerial', **o, 'vo': x.get('vo') or x.get('sub', '')}
        if t == 'board':
            return {'type': 'evidence', 'photos': x.get('photos', []), 'vo': x.get('vo', '')}
        if t in ('timejump', 'news', 'desktop'):
            return {k: v for k, v in x.items() if k not in ('pos', 'at', 'src')}
        return None
    for x in sc:
        if x.get('pos') == 'intro' and scene(x):
            st.append(scene(x))
    for P in E.get('parts', []):
        k = P['src']
        mids = sorted([x for x in sc if x.get('src') == k and x.get('pos') not in ('intro', 'end') and 'at' in x], key=lambda x: x['at'])
        for s, e in P.get('keep', []):
            cuts = [s] + [m['at'] for m in mids if s < m['at'] < e - 2] + [e]
            for a, b in zip(cuts, cuts[1:]):
                for m in mids:
                    if abs(m['at'] - a) < 0.01 and scene(m):
                        st.append(scene(m))
                if b - a >= 1:
                    st.append({'type': 'footage', 'src': k, 's': a, 'e': b})
    for x in sc:
        if x.get('pos') == 'end' and scene(x):
            st.append(scene(x))
    return st


# ---------------------------------------------------------------- remotion
def npx():
    n = shutil.which('npx') or shutil.which('npx.cmd')
    if not n:                                    # Node.js nahi — khud install (Mac brew / Windows winget)
        print('Node.js nahi hai — install kar raha hoon ...', flush=True)
        subprocess.run([sys.executable, os.path.join(os.path.dirname(STUDIO), 'CHECK-MY-PC.py'), '--fix'])
        for b in ('/opt/homebrew/bin', '/usr/local/bin', r'C:\Program Files\nodejs'):
            if os.path.isdir(b) and b not in os.environ.get('PATH', ''):
                os.environ['PATH'] = b + os.pathsep + os.environ.get('PATH', '')
        n = shutil.which('npx') or shutil.which('npx.cmd')
    if not n:
        sys.exit('❌ Node.js nahi hai — https://nodejs.org se LTS install karo (Mac: brew install node), phir dobara chalao')
    return n


def ensure_remotion():
    if not os.path.isdir(os.path.join(REM, 'node_modules', 'remotion')):
        print('Pehli dafa: Remotion install ho raha hai (2-3 min) ...', flush=True)
        npm = shutil.which('npm') or shutil.which('npm.cmd')
        r = subprocess.run([npm, 'install', '--no-audit', '--no-fund'], cwd=REM, capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f'❌ npm install fail:\n{r.stderr[-800:]}')
    hs = os.path.join(REM, 'node_modules', '.remotion', 'chrome-headless-shell')
    exe = glob.glob(os.path.join(hs, '*', '*', 'chrome-headless-shell*'))
    if not [e for e in exe if not e.endswith('.zip') and os.path.isfile(e)]:
        subprocess.run([npx(), 'remotion', 'browser', 'ensure'], cwd=REM, capture_output=True, text=True)
        for z in glob.glob(os.path.join(hs, '*.zip')):            # kabhi zip adhoori khulti hai — khud khol do
            plat = os.path.join(hs, os.path.splitext(os.path.basename(z))[0].replace('chrome-headless-shell-', ''))
            if not glob.glob(os.path.join(plat, '*', 'chrome-headless-shell')) and not glob.glob(os.path.join(plat, '*', 'chrome-headless-shell.exe')):
                shutil.rmtree(plat, ignore_errors=True); os.makedirs(plat, exist_ok=True)
                if shutil.which('unzip') and platform.system() != 'Windows':
                    subprocess.run(['unzip', '-q', '-o', z, '-d', plat])
                else:
                    zipfile.ZipFile(z).extractall(plat)
                    for f in glob.glob(os.path.join(plat, '*', 'chrome-headless-shell*')):
                        os.chmod(f, 0o755)


def remotion(cmd, props, out, public, extra=()):
    ensure_remotion()
    pj = os.path.join(public, 'props.json'); save_json(props, pj)
    r = subprocess.run([npx(), 'remotion', cmd, 'src/index.ts', 'DIPro', os.path.abspath(out), f'--props={pj}',
                        f'--public-dir={public}', '--log=error', *extra], cwd=REM, text=True)
    if r.returncode != 0 or not os.path.exists(out):
        sys.exit(f'❌ remotion {cmd} fail (upar error dekho)')


# ---------------------------------------------------------------- main
if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('project', nargs='?')
    ap.add_argument('--draft', action='store_true', help='edit.json se story draft (pehle se ho to --force)')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--preview', type=float); ap.add_argument('--still', type=float)
    ap.add_argument('--captions', nargs='?', const='LIST', help='caption style (box, yellow, bold, red ...)')
    ap.add_argument('--poster', action='store_true', help='CAPTION-STYLES.jpg banao');
    ap.add_argument('--highlights', action='store_true'); ap.add_argument('--out'); ap.add_argument('--size', default='1920x1080')
    a = ap.parse_args()
    if a.captions == 'LIST' or (not a.project and a.captions):
        print('Caption styles (edit.json: "captions": {"style": "yellow", "size": 60, "y": 0.8, "font": "anton", "upper": true, "words": 4,')
        print('                "color": "#FFFFFF", "active": "#FFD400", "bg": "rgba(0,0,0,0.7)"} — jo chaho badlo):')
        for k in CAPS:
            print(f'  {k:<11} {CAP_ABOUT[k]}')
        print('Poster: studio/templates/CAPTION-STYLES.jpg'); sys.exit()
    if not a.project:
        sys.exit(__doc__)
    need_ffmpeg()
    if a.poster:                                              # CAPTION-STYLES.jpg: har style ek hi lamhe par
        d = proj_dir(a.project); E = load_json(os.path.join(d, 'edit.json'), default={}); B = Build(d, E)
        fb = next((x for x in E.get('story') or [] if x.get('type') == 'footage'), None)
        if not fb:
            sys.exit('❌ story mein footage beat chahiye')
        ws = B.clip_words(fb['src'], fb['s'], fb['e'])
        t0 = max(ws, key=lambda w: sum(1 for v in ws if w[0] <= v[0] < w[0] + 1.6))[0] if ws else 0
        s0 = fb['s'] + max(0, t0 - 0.2)
        items = [dict(make_items(B, [{'type': 'footage', 'src': fb['src'], 's': s0, 'e': s0 + 1.5, 'tag': ''}])[0], cap=CAPS[k]) for k in CAPS]
        raw = os.path.join(B.A, 'caps.mp4')
        remotion('render', {'items': items, 'words': B.words, 'cap': CAPS['box']}, raw, B.A)
        from PIL import Image, ImageDraw
        tiles = []
        for i, k in enumerate(CAPS):
            fj = os.path.join(B.A, f'cap_{k}.jpg')
            sh(['ffmpeg', '-v', 'error', '-y', '-ss', f'{i * 1.5 + 1.2:.2f}', '-i', raw, '-frames:v', '1', '-q:v', '2', fj], 'poster frame')
            tiles.append((k, Image.open(fj).convert('RGB').resize((640, 360))))
        sheet = Image.new('RGB', (2 * 640, 5 * 400), (15, 15, 18)); dr = ImageDraw.Draw(sheet)
        from PIL import ImageFont
        fnt = ImageFont.truetype(os.path.join(ASSETS, 'fonts', 'Inter-Bold.ttf'), 22)
        for i, (k, im) in enumerate(tiles):
            x, y = i % 2 * 640, i // 2 * 400
            sheet.paste(im, (x, y + 40)); dr.text((x + 12, y + 8), f'{k}  —  {CAP_ABOUT[k]}', fill='white', font=fnt)
        po = os.path.join(STUDIO, 'templates', 'CAPTION-STYLES.jpg'); sheet.save(po, quality=85)
        print('✅', po); sys.exit()
    d = proj_dir(a.project); ep = os.path.join(d, 'edit.json')
    E = load_json(ep, default={})
    if a.captions:
        cap_style(E, a.captions)
        E['captions'] = dict(E.get('captions') or {}, style=a.captions); save_json(E, ep)
        print(f'✅ captions = {a.captions} ({CAP_ABOUT[a.captions]})')
        if not (a.still is not None or a.preview or a.draft):
            sys.exit()
    W, H = (int(v) for v in a.size.lower().split('x'))
    B = Build(d, E, (W, H))
    if a.draft:
        if E.get('story') and not a.force:
            sys.exit('ℹ️  edit.json mein story pehle se hai (dobara banana ho to --force)')
        E['story'] = draft(E, B); save_json(E, ep)
        print(f'✅ story draft: {len(E["story"])} beats -> edit.json "story". Ab transcript parh kar commentary ("vo") + order theek karo.'); sys.exit()

    if a.highlights:                                          # B templates: shuru ke 10-15 s
        vid = lambda k: k in B.SRC and not B.SRC[k].get('audio_only')
        hl = (E.get('highlights') or [x for x in E.get('story') or [] if x.get('type') == 'highlight'] or
              [{'type': 'highlight', 'src': c['src'], 's': c['s'], 'e': min(c['e'], c['s'] + 3.6)} for c in (E.get('cold_open') or []) if vid(c['src'])][:4])
        hl = [x for x in hl if vid(x['src'])]
        if not hl and (E.get('hook') or {}).get('e'):
            hk = E['hook']; L = hk['e'] - hk['s']
            hl = [{'type': 'highlight', 'src': hk['src'], 's': hk['s'] + i * L / 3, 'e': hk['s'] + i * L / 3 + min(3.6, L / 3)} for i in range(3)]
        if not hl:
            sys.exit('ℹ️  koi highlights nahi (edit.json "highlights" ya "cold_open")')
        items = make_items(B, [dict(x, type='highlight') for x in hl])
        out = a.out or os.path.join(d, 'out', 'HIGHLIGHTS.mp4')
        remotion('render', {'items': items, 'words': B.words, 'cap': cap_style(E), 'width': W, 'height': H}, out, B.A)
        print(f'✅ {out}  ({fmt_t(dur(out))})'); sys.exit()

    story = E.get('story')
    if not story:
        sys.exit(f'❌ edit.json mein "story" nahi. Pehle: python3 studio/tools/dipro.py {a.project} --draft')
    items = make_items(B, story)
    if a.preview:
        keep, t = [], 0.0
        for b in items:
            if t >= a.preview:
                break
            keep.append(b); t += b['dur']
        items = keep
    total = sum(b['dur'] for b in items)
    props = {'items': items, 'words': B.words, 'cap': cap_style(E), 'width': W, 'height': H, 'channel': C.get('CHANNEL_NAME', '')}
    print(f'{len(items)} beats | {fmt_t(total)} | captions {(E.get("captions") or {}).get("style", "box")}', flush=True)
    if a.still is not None:
        out = os.path.join(d, 'out', 'DIPRO_STILL.jpg')
        remotion('still', props, out, B.A, [f'--frame={int(min(a.still, total - 0.1) * FPS)}', '--image-format=jpeg'])
        print(f'✅ {out}'); sys.exit()
    out = os.path.join(d, 'out', 'DIPRO_PREVIEW.mp4' if a.preview else 'DIPRO.mp4')
    tmp = out + '.raw.mp4'
    remotion('render', props, tmp, B.A)
    sh(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], 'final encode')
    os.remove(tmp)
    save_json({'template': 'DIPRO', 'length': round(dur(out), 1), 'preview': bool(a.preview),
               'chapters': [], 'sources': [{'id': k, 'kind': s['kind'], 'title': s.get('title'), 'channel': s.get('channel'), 'url': s.get('url')}
                                           for k, s in B.SRC.items()]}, os.path.join(d, 'out', 'timeline.json'))
    print(f'✅ {out}  ({fmt_t(dur(out))}, DI Pro, captions {(E.get("captions") or {}).get("style", "box")})')
    if not a.preview:
        print('NEXT: python3 studio/tools/thumbnail.py', a.project, '&& python3 studio/tools/metadata.py', a.project)
