#!/usr/bin/env python3
"""Case dhoondo — bodycam library (official agency / raw / court sources, sub-niche wise) + naye uploads.

  python3 tools/find_case.py suggest --sub dui --n 8          # best unused cases is sub-niche ke (zyada views pehle)
  python3 tools/find_case.py search --text "karen|walmart" --n 10
  python3 tools/find_case.py search --channel "Sheriff" --min 5 --max 60
  python3 tools/find_case.py ideas --sub murder               # competitors ke viral cases (sirf CASE pehchano, footage nahi)
  python3 tools/find_case.py subs                             # har sub-niche mein kitne cases
  python3 tools/find_case.py use <video_id>                   # is case par video bana li (dobara suggest nahi hogi)
  python3 tools/find_case.py stats

Library teacher ke server se aati hai (license): python3 tools/license.py library
Naye uploads: python3 tools/update.py  -> library/new.csv (yeh bhi search mein shamil)
"""
import argparse, csv, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import license as lic
lic.require()

LIB = os.path.join(ROOT, 'library')
USED = os.path.join(LIB, 'used.json')
MINLEN = {'murder': 25, 'interrogation': 20, 'court': 15, 'dui': 10, 'chase': 8, 'karen': 10, 'sovereign': 10, 'audit': 10,
          'shooting': 10, 'jail': 10, 'mixed': 12, 'spanish': 12}   # suggest ka default --min (sub-niche length)
SUBS = ['murder', 'interrogation', 'court', 'dui', 'chase', 'karen', 'sovereign', 'audit', 'shooting', 'jail', 'mixed', 'spanish']


def load(names=('videos.csv', 'new.csv')):
    rows = []
    for name in names:
        p = os.path.join(LIB, name)
        if os.path.exists(p):
            with open(p, newline='', encoding='utf-8') as f:
                rows += list(csv.DictReader(f))
    if not rows:
        sys.exit('❌ library khali. Chalao: python3 tools/license.py library   (aur naye uploads: python3 tools/update.py)')
    seen, out = set(), []
    for r in rows:
        if r['video_id'] in seen:
            continue
        seen.add(r['video_id']); out.append(r)
    return out


def used():
    try:
        return set(json.load(open(USED)))
    except Exception:
        return set()


def num(x):
    try:
        return int(float(x))
    except (TypeError, ValueError):
        return 0


def show(rs, n):
    for r in rs[:n]:
        print(f"- {r['title'][:90]}\n    {r['channel']} [{r.get('source_type', '')} · {r.get('sub', '')}] · {(str(num(r.get('duration')) // 60) + ' min') if r.get('duration') else 'NEW'} · "
              f"{num(r.get('views')):,} views · {r['url']}")
        if r.get('source_type') == 'COMPETITOR':
            print("    ⚠️  competitor ki EDITED video — sirf case pehchano. Footage isi case ki OFFICIAL / raw video se lo "
                  "(search: '<case> bodycam released police department' / '<case> 911 call').")
    print(f'({min(n, len(rs))} of {len(rs)})')


ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['suggest', 'search', 'ideas', 'subs', 'use', 'stats'])
ap.add_argument('arg', nargs='?'); ap.add_argument('--n', type=int, default=8); ap.add_argument('--text'); ap.add_argument('--channel')
ap.add_argument('--sub', choices=SUBS); ap.add_argument('--media', action='store_true', help='TV / news (A&E waghera) bhi dikhao — sirf case IDEA, footage nahi'); ap.add_argument('--official', action='store_true', help='sirf police / sheriff agency ki apni videos')
ap.add_argument('--min', type=float, default=None); ap.add_argument('--max', type=float, default=180)
a = ap.parse_args()
R = load(('competitor_videos.csv',) if a.cmd == 'ideas' else ('videos.csv', 'new.csv')); U = used()
if a.cmd == 'use':
    if not a.arg:
        sys.exit('video_id do')
    U.add(a.arg); json.dump(sorted(U), open(USED, 'w')); print('✅ marked used:', a.arg); sys.exit()
if a.cmd == 'stats':
    print(len(R), 'source videos |', len({r['channel'] for r in R}), 'channels |', len(U), 'used'); sys.exit()
if a.cmd == 'subs':
    for k in SUBS:
        print(f'{k:14s} {sum(1 for r in R if r.get("sub") == k and r["video_id"] not in U)}')
    sys.exit()
if a.min is None:   # suggest --sub: default = sub-niche ki kam se kam length (jo cases range mein hain wohi pehle)
    a.min = MINLEN.get(a.sub, 3) if (a.cmd == 'suggest' and a.sub) else 3
rs = [r for r in R if r['video_id'] not in U and (not r.get('duration') or a.min * 60 <= num(r.get('duration')) <= a.max * 60)]
if a.sub:
    rs = [r for r in rs if r.get('sub') == a.sub]
if a.text:
    rs = [r for r in rs if re.search(a.text, r['title'], re.I)]
if a.official:
    rs = [r for r in rs if r.get('source_type') in ('OFFICIAL', 'agency')]
if a.channel:
    rs = [r for r in rs if a.channel.lower() in r['channel'].lower()]
if a.cmd == 'suggest' and not a.media:   # TV / news channels (A&E, Real World Police...) = copyright: suggest mein nahi
    rs = [r for r in rs if r.get('source_type') != 'media']
rs.sort(key=lambda r: -num(r.get('views')))
show(rs, a.n)
