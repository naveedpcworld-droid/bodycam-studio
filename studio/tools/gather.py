#!/usr/bin/env python3
"""Dr Insanity case gather + GATE — ek case ke SAARE hisse dhoondo; kam hon to case REJECT.

  python3 studio/tools/gather.py <project> --case "Chris Watts" --agency "Frederick Police" --place "Frederick, Colorado"
  python3 studio/tools/gather.py <project> --case "..." --n 6          # har kind ke 6 results

Kya karta hai (sirf dhoondta hai, download nahi):
  har kind (911 · bodycam · dashcam · cctv · interrogation · interview · court · sentencing · briefing · broll)
  ke liye YouTube search -> title / channel / minutes / url -> channel ka check:
    ✅ library/sources.csv wala agency / court / DA channel   ⚠️ anjaan channel (khud dekho)   ❌ competitor (KABHI source nahi)
  -> studio/projects/<p>/case/candidates.json + case/GATHER.md + GATE faisla.

GATE (HARD): DI template tabhi jab agency/court ki ORIGINALS mein kul 4+ kinds hon: footage (bodycam/dashcam/cctv/heli)
+ kahani (911 / interrogation / interview / court / sentencing) + baqi (dispatch / briefing / broll ...).
✅ PASS · ⚠️ CHECK (sirf TV / anjaan channels par — frames dekh kar hi) · ❌ REJECT — woh case DI mein mat banao
(B01-B12 wala simple edit ho sakta hai, ya doosra case). Library (videos.csv) pehle scan hoti hai — case number bhi chalta hai.

Photos / akhbar / tareekhein: Claude EGO Lite browser (ego-browser) se — CLAUDE.md section 6 dekho.
"""
import argparse, csv, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import proj_dir, save_json, STUDIO, tool_cmd

ROOT = os.path.dirname(STUDIO)
LIB = os.path.join(ROOT, 'library')
Q = {
    '911':           ['"{case}" 911 call', '{agency} 911 call {case}'],
    'bodycam':       ['"{case}" bodycam', '{agency} body camera {case}'],
    'dashcam':       ['"{case}" dashcam'],
    'cctv':          ['"{case}" surveillance video'],
    'interrogation': ['"{case}" interrogation', '"{case}" police interview full'],
    'interview':     ['"{case}" family interview', '"{case}" detective interview'],
    'court':         ['"{case}" trial', '"{case}" court hearing'],
    'sentencing':    ['"{case}" sentencing', '"{case}" verdict'],
    'briefing':      ['{agency} press conference {case}'],
    'broll':         ['{agency} {case} crime scene video', '{agency} {case} evidence video'],
}
SIDE = {'bodycam', 'dashcam', 'cctv', 'helicopter'}
STORY = {'911', 'interrogation', 'interview', 'court', 'sentencing'}
EXTRA = {'dispatch', 'briefing', 'broll', 'jail'}
KIND_RE = [('911', r'\b911\b'), ('dispatch', r'dispatch|radio traffic'), ('helicopter', r'air support|helicopter|aerial|starchase|drone'),
           ('cctv', r'surveillance|cctv|security cam|doorbell|ring cam'), ('dashcam', r'in[- ]?car|\bicc\b|dash ?cam'),
           ('interrogation', r'interrogat|suspect interview|police interview|confession'), ('interview', r'\binterview'),
           ('sentencing', r'sentenc|verdict'), ('court', r'\bcourt|trial|hearing|arraign'), ('briefing', r'press conference|briefing|critical incident|community briefing|message from'),
           ('jail', r'booking|jail'), ('bodycam', r'body ?cam|body[- ]worn|\bbwc\b|axon'), ('broll', r'scene|evidence|drone')]


def kind_of(title):
    for k, p in KIND_RE:
        if re.search(p, title, re.I):
            return k
    return 'bodycam'


def from_library(words):
    """library/videos.csv (agency + raw channels) mein case ke saare videos — har officer ki BWC, har 911 call."""
    p = os.path.join(LIB, 'videos.csv')
    if not os.path.exists(p) or not words:
        return []
    return [r for r in csv.DictReader(open(p, encoding='utf-8')) if r.get('source_type') in ('agency', 'raw')
            and all(w in r['title'].lower() for w in words)]
NEWS_TV = re.compile(r'\b(news|abc|nbc|cbs|fox ?\d*|cnn|kare|wsb|kmov|wfaa|ktla|khou|wral|9news|7news|13news|inside edition|court ?tv|law ?& ?crime|lawandcrime)\b', re.I)


def norm(s):
    return re.sub(r'[^a-z0-9]', '', (s or '').lower())


def load_channels(fn, key='name'):
    p = os.path.join(LIB, fn)
    if not os.path.exists(p):
        return {}, {}
    rows = list(csv.DictReader(open(p, encoding='utf-8')))
    by_url = {r['url'].rstrip('/').split('/')[-1]: r for r in rows if r.get('url')}
    return {norm(r[key]): r for r in rows}, by_url


def search(q, n):
    yd = tool_cmd('yt-dlp')
    r = subprocess.run([*yd, '--flat-playlist', '-J', '--no-warnings', f'ytsearch{n}:{q}'], capture_output=True, text=True, timeout=180)
    try:
        return json.loads(r.stdout).get('entries') or []
    except Exception:
        return []


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('project'); ap.add_argument('--case', required=True, help='suspect / victim ka naam ya case ka naam')
    ap.add_argument('--agency', default='', help='police / sheriff department'); ap.add_argument('--place', default='')
    ap.add_argument('--n', type=int, default=5)
    a = ap.parse_args()
    d = proj_dir(a.project); cd = os.path.join(d, 'case'); os.makedirs(cd, exist_ok=True)
    SRC_N, SRC_ID = load_channels('sources.csv'); COMP_N, COMP_ID = load_channels('competitors.csv')
    words = [w for w in re.findall(r'[a-z0-9]+', a.case.lower()) if len(w) > 2]
    out, seen = {}, set()
    LR = from_library(words)                       # pehle library (agency channels ki poori list)
    for r in LR:
        k = kind_of(r['title']); seen.add(r['video_id'])
        out.setdefault(k, []).append({'id': r['video_id'], 'title': r['title'], 'channel': r['channel'],
                                      'min': round(int(r['duration'] or 0) / 60, 1), 'url': r['url'], 'verdict': '✅ agency/court channel (library)'})
    if LR:
        print(f'library: {len(LR)} agency videos is case ke', flush=True)
    for kind, qs in Q.items():
        res = []
        for q in qs:
            q = q.format(case=a.case, agency=a.agency).strip()
            for e in search(q, a.n):
                vid = e.get('id')
                if not vid or vid in seen:
                    continue
                t = e.get('title') or ''; ch = e.get('channel') or e.get('uploader') or ''
                cid = e.get('channel_id') or ''
                if words and not all(w in t.lower() for w in words):        # naam title mein na ho -> doosra case
                    continue
                if norm(ch) in COMP_N or cid in COMP_ID:
                    verdict = '❌ competitor (kabhi source nahi)'
                elif (norm(ch) in SRC_N or cid in SRC_ID) and (SRC_N.get(norm(ch)) or SRC_ID.get(cid))['type'] in ('agency', 'raw'):
                    verdict = '✅ agency/court channel'
                elif norm(ch) in SRC_N or cid in SRC_ID:
                    verdict = '⚠️ TV station — sirf FULL raw release, logo na ho (behtar: agency ka original)'
                elif NEWS_TV.search(ch):
                    verdict = '❌ TV news / Court TV (copyright)'
                else:
                    verdict = '⚠️ anjaan — frames + watermark dekho'
                seen.add(vid)
                res.append({'id': vid, 'title': t, 'channel': ch, 'min': round((e.get('duration') or 0) / 60, 1),
                            'url': f'https://www.youtube.com/watch?v={vid}', 'verdict': verdict})
        out.setdefault(kind, [])
        out[kind] = out[kind] + [r for r in res if not r['verdict'].startswith('❌')] + [r for r in res if r['verdict'].startswith('❌')]
        ok = [r for r in out[kind] if not r['verdict'].startswith('❌')]
        print(f'{kind:14s} {len(ok)} usable / {len(out[kind])} found', flush=True)
    print('sab kinds:', ', '.join(f'{k} {len([r for r in v if not r["verdict"].startswith("❌")])}' for k, v in out.items() if v), flush=True)
    sure = {k for k, v in out.items() if any(r['verdict'].startswith('✅') for r in v)}
    maybe = {k for k, v in out.items() if any(not r['verdict'].startswith('❌') for r in v)}
    ok = lambda K: bool(K & SIDE) and bool(K & STORY) and len(K) >= 4      # footage + kahani (911/interrogation/court) + kul 4 kinds
    passed = ok(sure); check = not passed and ok(maybe)
    gate = {'pass': passed, 'check': check, 'confirmed': sorted(sure), 'to_check': sorted(maybe - sure),
            'why': ('✅ PASS — agency/court ki originals mil gayin, DI template bana sakte ho' if passed else
                    f'⚠️ CHECK — confirmed sirf {", ".join(sorted(sure)) or "kuch nahi"}; {", ".join(sorted(maybe - sure))} ⚠️ channels par hain. '
                    'Har ⚠️ video ke frames dekho (logo / news bug / doosre ki editing = mat lo). Saaf original mile to hi aage, warna REJECT.'
                    if check else
                    f'❌ REJECT — sirf {", ".join(sorted(maybe)) or "kuch nahi"} mila; DI ke liye kul 4+ kinds chahiye: footage (bodycam/dashcam/cctv/heli) '
                    '+ kahani (911 / interrogation / interview / court / sentencing) + aur (dispatch / briefing / broll...). Doosra case lo ya simple B-template.')}
    save_json({'case': a.case, 'agency': a.agency, 'place': a.place, 'gate': gate, 'kinds': out}, os.path.join(cd, 'candidates.json'))
    md = [f'# {a.case} — case gather', '', f'**GATE:** {gate["why"]}', '',
          'Har ⚠️ wali video: download se pehle 3-4 frames dekho (channel logo / news watermark = mat lo).', '']
    for k, v in out.items():
        md += [f'## {k} ({len(v)})', ''] + [f'- {r["verdict"]} · {r["min"]} min · {r["channel"]} · [{r["title"]}]({r["url"]})' for r in v] + ['']
    md += ['## Photos / akhbar (EGO Lite se — CLAUDE.md section 6)', '', '- [ ] suspect / victim ki photo (agency / court / family jo news ne chhapi) -> photos/',
           '- [ ] 1-2 akhbar headlines + paper ka naam + tareekh (asli) -> edit.json scenes news', '- [ ] address / jagah (aerial ke liye) -> scenes aerial place',
           '- [ ] har photo ka URL -> photos/SOURCES.txt']
    open(os.path.join(cd, 'GATHER.md'), 'w', encoding='utf-8').write('\n'.join(md))
    print(gate['why']); print('->', os.path.join(cd, 'GATHER.md'))
    sys.exit(0 if passed else 1 if check else 2)
