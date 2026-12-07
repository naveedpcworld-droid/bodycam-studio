#!/usr/bin/env python3
"""Naye bodycam uploads — library/sources.csv ke original channels (police / sheriff / state patrol / raw / court) ka RSS.

  python3 tools/update.py            # library sync (teacher ki nayi files) + har source ke naye uploads -> library/new.csv
  python3 tools/update.py --days 60

Sirf police footage titles (bodycam / dashcam / 911 / critical incident / pursuit / interview / sentencing ...); press conference,
recruiting, community events skip. Ek video ek dafa hi aati hai (library/seen.json). Koi footage download nahi hota — sirf links.
"""
import argparse, csv, json, os, re, sys, time, urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import license as lic
lic.require()

LIB = os.path.join(ROOT, 'library')
SRC = os.path.join(LIB, 'sources.csv'); NEW = os.path.join(LIB, 'new.csv'); SEEN = os.path.join(LIB, 'seen.json')
GOOD = re.compile(r'body ?cam|body[- ]worn|dash ?cam|911|9-1-1|critical incident|officer[- ]involved|pursuit|chase|arrest|'
                  r'traffic stop|dui|interview|interrogat|sentenc|verdict|booking|use of force|footage', re.I)
BAD = re.compile(r'press conference|recruit|hiring|academy|graduation|ceremony|award|community|#shorts|podcast|town hall|'
                 r'reacts?\b|explained|analysis', re.I)
SUBRX = [('chase', r'pursuit|chase|pit\b|helicopter'), ('dui', r'dui|dwi|traffic stop|sobriety'), ('shooting', r'shooting|critical incident|officer[- ]involved|shots'),
         ('court', r'sentenc|verdict|trial|court'), ('interrogation', r'interview|interrogat'), ('jail', r'jail|booking|inmate'),
         ('murder', r'murder|homicide|killed')]
FIELDS = ['sub', 'channel', 'source_type', 'video_id', 'title', 'duration', 'views', 'url', 'published']

ap = argparse.ArgumentParser(); ap.add_argument('--days', type=int, default=45)
a = ap.parse_args()
lic.sync_library()
if not os.path.exists(SRC):
    sys.exit('❌ library/sources.csv nahi — teacher ne library upload nahi ki ya: python3 tools/license.py library')
srcs = list(csv.DictReader(open(SRC, newline='', encoding='utf-8')))
try:
    seen = set(json.load(open(SEEN)))
except Exception:
    seen = set()


def feed(row):
    cid = row['url'].rstrip('/').rsplit('/', 1)[-1]
    try:
        x = urllib.request.urlopen(urllib.request.Request(f'https://www.youtube.com/feeds/videos.xml?channel_id={cid}',
                                                          headers={'User-Agent': 'Mozilla/5.0'}), timeout=20).read()
        root = ET.fromstring(x)
    except Exception:
        return row, []
    ns = {'a': 'http://www.w3.org/2005/Atom', 'yt': 'http://www.youtube.com/xml/schemas/2015', 'm': 'http://search.yahoo.com/mrss/'}
    out = []
    for e in root.findall('a:entry', ns):
        vid = e.findtext('yt:videoId', '', ns); t = e.findtext('a:title', '', ns); pub = e.findtext('a:published', '', ns)[:10]
        st = e.find('m:group/m:community/m:statistics', ns)
        out.append({'video_id': vid, 'title': t, 'published': pub, 'views': st.get('views') if st is not None else ''})
    return row, out


cut = time.strftime('%Y-%m-%d', time.gmtime(time.time() - a.days * 86400))
rows = list(csv.DictReader(open(NEW, newline='', encoding='utf-8'))) if os.path.exists(NEW) else []
added = 0
with ThreadPoolExecutor(8) as ex:
    for row, vs in ex.map(feed, srcs):
        for v in vs:
            if v['video_id'] in seen or v['published'] < cut or not GOOD.search(v['title']) or BAD.search(v['title']):
                continue
            seen.add(v['video_id']); added += 1
            sub = next((k for k, rx in SUBRX if re.search(rx, v['title'], re.I)), 'mixed')
            rows.append({'sub': sub, 'channel': row['name'], 'source_type': row.get('type', ''), 'video_id': v['video_id'], 'title': v['title'],
                         'duration': '', 'views': v['views'], 'url': f'https://www.youtube.com/watch?v={v["video_id"]}',
                         'published': v['published']})
with open(NEW, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, FIELDS); w.writeheader(); w.writerows(rows)
json.dump(sorted(seen), open(SEEN, 'w'))
print(f'✅ {len(srcs)} sources checked · {added} naye police-footage uploads -> library/new.csv')
print('   (duration RSS mein nahi hoti. Download se pehle frames dekho: watermark / competitor branding = mat lo.)')
