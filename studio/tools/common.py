"""Shared helpers for Bodycam Studio: paths, config, ffmpeg, templates, fonts, multi-source cases."""
import json, os, platform, shutil, subprocess, sys

STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(STUDIO)
TEMPLATES = os.path.join(STUDIO, 'templates')
PROJECTS = os.path.join(STUDIO, 'projects')
ASSETS = os.path.join(STUDIO, 'assets')
FPS = 30

sys.path.insert(0, os.path.join(ROOT, 'tools'))
import license as _lic                           # one key = one PC (teacher deta hai)
_lic.require()


def proj_dir(name):
    if not name or any(c in name for c in '/\\') or name.startswith('.'):
        sys.exit(f'❌ project ka naam sirf letters/numbers/dash ho: {name!r}')
    d = os.path.join(PROJECTS, name)
    os.makedirs(d, exist_ok=True)
    return d


def cfg():
    """studio/config.env (student ki apni keys) + environment override."""
    c = {}
    p = os.path.join(STUDIO, 'config.env')
    if os.path.exists(p):
        for ln in open(p, encoding='utf-8'):
            ln = ln.strip()
            if ln and not ln.startswith('#') and '=' in ln:
                k, v = ln.split('=', 1)
                c[k.strip()] = v.split(' #')[0].strip().strip('"')
    for k in list(c) + ['VOICE_PROVIDER', 'AI33_KEY', 'AI84_KEY', 'ELEVENLABS_KEY', 'SCRIPT_PROVIDER', 'SCRIPT_API_KEY']:
        if os.environ.get(k):
            c[k] = os.environ[k]
    return c


def tool_cmd(name, module=None):
    """CLI that may only exist as a python module on Windows: yt-dlp, edge-tts."""
    exe = shutil.which(name)
    return [exe] if exe else [sys.executable, '-m', module or name.replace('-', '_')]


def need_ffmpeg():
    for t in ('ffmpeg', 'ffprobe'):
        if not shutil.which(t):
            sys.exit(f'❌ {t} nahi mila. Mac: brew install ffmpeg | Windows: winget install Gyan.FFmpeg')


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        sys.exit(f'❌ command fail: {" ".join(map(str, cmd[:4]))} ...\n{(r.stderr or "")[-800:]}')
    return r


def dur(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                         capture_output=True, text=True).stdout.strip()
    try:
        return float(out)
    except ValueError:
        return 0.0


def video_size(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                          '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip()
    w, h = out.split(',')[:2]
    return int(w), int(h)


def has_audio(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index', '-of', 'csv=p=0', path],
                         capture_output=True, text=True).stdout.strip()
    return bool(out)


def h264_args(quality='high'):
    """Hardware encoder on macOS, libx264 elsewhere."""
    if platform.system() == 'Darwin':
        return ['-c:v', 'h264_videotoolbox', '-b:v', '8M' if quality == 'high' else '3M', '-pix_fmt', 'yuv420p']
    return ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20' if quality == 'high' else '26', '-pix_fmt', 'yuv420p']


def load_json(path, default=None):
    if not os.path.exists(path):
        if default is not None:
            return default
        sys.exit(f'❌ missing: {path}')
    return json.load(open(path, encoding='utf-8'))


def save_json(obj, path):
    tmp = path + '.tmp'
    json.dump(obj, open(tmp, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    os.replace(tmp, path)


def list_templates():
    return sorted(d for d in os.listdir(TEMPLATES) if os.path.isfile(os.path.join(TEMPLATES, d, 'template.json')))


def load_template(tid):
    """'B3', 'B03' ya poora folder naam 'B03-bodycam-ui'. Student templates: S01-..."""
    def key(x):
        import re
        m = re.match(r'([A-Z]+)0*(\d+)$', x.split('-')[0].upper())
        return (m.group(1), m.group(2)) if m else (x.upper(), '')
    for d in list_templates():
        if d == tid or key(d) == key(tid):
            t = json.load(open(os.path.join(TEMPLATES, d, 'template.json'), encoding='utf-8'))
            t['dir'] = os.path.join(TEMPLATES, d)
            t['id'] = d
            return t
    sys.exit(f'❌ template {tid} nahi mila. Available: {", ".join(list_templates())}')


def font(kind='bold'):
    """Bundled open fonts (studio/assets/fonts) so Mac + Windows look the same."""
    names = {'bold': 'Anton-Regular.ttf', 'sans': 'Inter-Bold.ttf', 'serif': 'PlayfairDisplay-Bold.ttf',
             'mono': 'CourierPrime-Bold.ttf'}
    p = os.path.join(ASSETS, 'fonts', names.get(kind, names['sans']))
    return p if os.path.exists(p) else None


def ass_path(p):
    """path usable inside an ffmpeg filter argument (Windows: C:\\x -> C\\:/x)."""
    p = os.path.abspath(p).replace('\\', '/')
    return "'" + p.replace(':', '\\:').replace("'", "\\'") + "'"


def cat_path(p):
    return os.path.abspath(p).replace('\\', '/').replace("'", "'\\''")


# ---- sub-niches (Overview research: 12 sub-niches, editing levels L1-L5) ----
SUBNICHES = {
    'murder':        {'name': 'Murder case doc (911 -> bodycam -> interrogation -> court)', 'level': 'L5', 'minutes': (30, 60), 'template': 'B04'},
    'interrogation': {'name': 'Bodycam + interrogation story', 'level': 'L4', 'minutes': (20, 45), 'template': 'B05'},
    'court':         {'name': 'Courtroom & sentencing', 'level': 'L4', 'minutes': (15, 35), 'template': 'B11'},
    'dui':           {'name': 'DUI & traffic stops', 'level': 'L3', 'minutes': (10, 25), 'template': 'B03'},
    'chase':         {'name': 'Chases & pursuits (dashcam / helicopter)', 'level': 'L3', 'minutes': (10, 25), 'template': 'B10'},
    'karen':         {'name': 'Karens & entitled people', 'level': 'L3', 'minutes': (10, 25), 'template': 'B02'},
    'sovereign':     {'name': 'Sovereign citizens', 'level': 'L3', 'minutes': (10, 25), 'template': 'B02'},
    'audit':         {'name': 'Audits & cop misconduct', 'level': 'L3', 'minutes': (12, 30), 'template': 'B07'},
    'shooting':      {'name': 'Shootings & use of force (critical incidents)', 'level': 'L4', 'minutes': (12, 30), 'template': 'B04'},
    'jail':          {'name': 'Jail & booking', 'level': 'L3', 'minutes': (12, 30), 'template': 'B01'},
    'mixed':         {'name': 'Mixed bodycam (any arrest with a story)', 'level': 'L3', 'minutes': (12, 30), 'template': 'B03'},
    'spanish':       {'name': 'Spanish bodycam (same formats)', 'level': 'L3', 'minutes': (12, 30), 'template': 'B03'},
}
# source kinds inside one case — order = story order (Dr Insanity style)
KINDS = {'911': 'THE 911 CALL', 'dispatch': 'THE DISPATCH', 'cctv': 'THE SURVEILLANCE', 'dashcam': 'THE DASHCAM',
         'bodycam': 'THE BODYCAM', 'helicopter': 'THE CHASE', 'interrogation': 'THE INTERROGATION', 'jail': 'THE BOOKING',
         'court': 'THE COURTROOM', 'sentencing': 'THE SENTENCING', 'briefing': 'THE BRIEFING',
         'broll': 'THE SCENE', 'interview': 'THE INTERVIEW'}
# broll = agency / DA ki jaari ki hui scene / evidence / drone video; interview = family / detective ka asli interview
# (sirf agency, DA, court ya family ka apna channel — TV news package kabhi nahi)
ORDER = list(KINDS)


def sources(d):
    """project sources (story order). sources.json = [{id, kind, label, title, url, channel}]; files sources/<id>.mp4"""
    S = load_json(os.path.join(d, 'sources.json'), default=[])
    for s in S:
        s['file'] = os.path.join(d, 'sources', s['id'] + '.mp4')
        s['tx'] = os.path.join(d, 'sources', s['id'] + '.tx.json')
    return sorted(S, key=lambda s: (ORDER.index(s['kind']) if s['kind'] in ORDER else 99, s.get('order', 0)))


def target_len(src_sec, sub='mixed'):
    """Default final length (seconds) from the sub-niche range (competitors' typical length)."""
    lo, hi = SUBNICHES.get(sub, SUBNICHES['mixed'])['minutes']
    return max(min(src_sec * 0.9, hi * 60), min(src_sec, lo * 60))


def fmt_t(s):
    s = int(s)
    return f'{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}' if s >= 3600 else f'{s // 60}:{s % 60:02d}'
