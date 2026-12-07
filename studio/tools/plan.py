#!/usr/bin/env python3
"""Step 2 — edit plan for the whole case (sab sources): parts in story order, kya kaatna, hook, chapters.

  python3 studio/tools/plan.py <project>                 # writes edit.json (Claude phir isay theek kare)
  python3 studio/tools/plan.py <project> --minutes 30    # apni length
  python3 studio/tools/plan.py <project> --show          # current plan

edit.json (sab editable, time = us source ka second):
  parts     [{"src": "911", "label": "THE 911 CALL", "keep": [[s, e], ...], "vo": ""}, {"src": "bodycam", ...}, ...]
            har part se pehle section card aata hai (label). Tarteeb badalni ho to parts ki tarteeb badlo.
  hook      {"src": "bodycam", "s": .., "e": .., "text": "BIG HOOK TEXT"}   cold open (asli awaaz)
  chapters  [{"src": "bodycam", "at": sec, "title": "HE REACHES FOR IT", "vo": ""}]
  intro_vo  optional narrator line (khali = koi VO nahi)
  facts     {"charge", "date", "agency", "subject"}   sirf jo PAKKA ho
  blur      [{"src": "bodycam", "at": sec, "dur": 6, "x": 0-1, "y": 0-1, "w": 0-1, "h": 0-1}]   chehre / number plate / bachay
  marks / photos / map / case_cards   (templates jinke "features" mein hon — studio/CLAUDE.md)
Rule: chase / dashcam / cctv ki action kabhi nahi katti (sirf bahut lambi khamoshi); interrogation / court mein dead air katti hai.
"""
import argparse, array, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import proj_dir, load_json, save_json, dur, target_len, fmt_t, sources, KINDS, SUBNICHES

HEAT = re.compile(r"\b(kill\w*|dead|murder\w*|shot|shoot\w*|stab\w*|blood|gun|knife|weapon|drop it|hands up|show me your hands|"
                  r"get on the ground|stop resisting|taser|tase|lie|lying|liar|lawyer|truth|swear|cry\w*|sorry|confess\w*|"
                  r"fuck\w*|shit|damn|bitch|evidence|dna|camera|arrest\w*|under arrest|prison|jail|baby|kid|child|"
                  r"911|help me|please|oh my god|traveling|sovereign|license|registration|drunk|drinking|manager|"
                  r"do you know who i am|sentenc\w*|guilty|life|years)\b", re.I)
CHAP = [('THE CALL', r"\b(911 what'?s|what is the address|what'?s your emergency|send (the )?police)\b"),
        ('POLICE ARRIVE', r'\b(police department|sheriff\'?s office|show me your hands|come out)\b'),
        ('THE STOP', r'\b(license and registration|reason i stopped you|step out of the (car|vehicle))\b'),
        ('THE TEST', r'\b(follow my finger|walk and turn|one leg stand|breathalyzer|blow into)\b'),
        ('IT ESCALATES', r'\b(stop resisting|get on the ground|taser|put your hands behind)\b'),
        ('UNDER ARREST', r"\b(you'?re under arrest|placing you under arrest)\b"),
        ('THE RIGHTS', r'\b(miranda|right to remain silent)\b'),
        ('THE STORY CHANGES', r"\b(that's not what you said|you just said|you're lying)\b"),
        ('THE ADMISSION', r"\b(i did it|i killed|i shot|i stabbed|it was me|it was an accident)\b"),
        ('THE VERDICT', r'\b(we the jury|find the defendant|guilty)\b'),
        ('THE SENTENCE', r'\b(hereby sentence|sentenced to|life in prison|years in (the )?department of corrections)\b')]
LOOSE = {'dashcam', 'helicopter', 'cctv', 'bodycam', '911', 'dispatch'}           # action / tension: keep silences longer

ap = argparse.ArgumentParser()
ap.add_argument('project'); ap.add_argument('--minutes', type=float); ap.add_argument('--show', action='store_true')
ap.add_argument('--force', action='store_true', help='purana edit.json overwrite karo')
a = ap.parse_args()
d = proj_dir(a.project); ep = os.path.join(d, 'edit.json')
CASE = load_json(os.path.join(d, 'case.json'), default={'sub': 'mixed'})
if a.show:
    E = load_json(ep)
    for p in E['parts']:
        print(f"[{p['src']}] {p['label']}: {len(p['keep'])} pieces = {fmt_t(sum(e - s for s, e in p['keep']))}")
    hk = E['hook']; print(f"hook {hk['src']} {fmt_t(hk['s'])}-{fmt_t(hk['e'])} \"{hk['text']}\"")
    for c in E['chapters']:
        print(f"  [{c['src']} {fmt_t(c['at'])}] {c['title']}")
    sys.exit()
if os.path.exists(ep) and not a.force:
    sys.exit('edit.json pehle se hai (edits bach gaye). Dobara banana ho: --force. Dekhna: --show')

SRC = [s for s in sources(d) if os.path.exists(s['file']) and os.path.exists(s['tx'])]
if not SRC:
    sys.exit('❌ koi source nahi. Pehle: python3 studio/tools/fetch.py <project> <url> --kind bodycam')
TX = {s['id']: load_json(s['tx']) for s in SRC}
L = {s['id']: dur(s['file']) for s in SRC}
total = sum(L.values())
target = a.minutes * 60 if a.minutes else target_len(total, CASE.get('sub', 'mixed'))


def loud(sid, file):
    """gunshots / screams / crashes are not words -> find audio peaks (0.5 s windows, 4x louder than usual)."""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', file, '-vn', '-ac', '1', '-ar', '2000', '-f', 's16le', '-'],
                         capture_output=True).stdout
    a = array.array('h'); a.frombytes(raw[:len(raw) // 2 * 2])
    pk = [max(max(a[i:i + 1000]), -min(a[i:i + 1000])) for i in range(0, len(a) - 1000, 1000)]
    if not pk:
        return []
    med = sorted(pk)[len(pk) // 2] or 1
    return [i * 0.5 for i, v in enumerate(pk) if v > max(med * 4, 12000)]


def islands(sid, kind):
    """speech islands; silences longer than `gap` shrink. Action sources keep long silences (something is happening)."""
    T = TX[sid]; tot = L[sid]
    if kind in ('dashcam', 'helicopter', 'cctv'):
        return [[0, tot]]
    gap, pad = (8.0, 2.0) if kind in LOOSE else (3.0, 0.4)
    keep, cur = [], None
    for s in T:
        a0, b0 = max(0, s['s'] - pad), min(tot, s['e'] + pad)
        if cur and a0 - cur[1] <= gap:
            cur[1] = b0
        else:
            if cur:
                keep.append(cur)
            cur = [a0, b0]
    if cur:
        keep.append(cur)
    extra = [[max(0, t - 4), min(tot, t + 6)] for t in LOUD.get(sid, [])]
    if kind in ('bodycam', 'helicopter', 'cctv', 'dashcam'):
        extra.append([max(0, tot - 60), tot])              # ending (shots / arrest) always stays
    keep = sorted(keep + extra)
    merged = []
    for s0, e0 in keep:
        if merged and s0 - merged[-1][1] <= gap:
            merged[-1][1] = max(merged[-1][1], e0)
        else:
            merged.append([s0, e0])
    return merged or [[0, tot]]


def length(k):
    return sum(e - s for s, e in k)


def heat(sid, s, e):
    T = TX[sid]
    txt = ' '.join(x['t'] for x in T if s <= x['s'] < e)
    return len(txt.split()) / max(1, e - s) + 0.08 * len(HEAT.findall(txt))


LOUD = {s['id']: loud(s['id'], s['file']) for s in SRC}
print('loud moments (gunshots / shouting):', {k: len(v) for k, v in LOUD.items()})
parts = [{'src': s['id'], 'kind': s['kind'], 'label': s.get('label') or KINDS.get(s['kind'], s['kind'].upper()),
          'keep': islands(s['id'], s['kind']), 'vo': ''} for s in SRC]
for i, p in enumerate(parts):                         # 2 bodycams -> THE BODYCAM, THE SECOND BODYCAM
    same = [q for q in parts[:i] if q['kind'] == p['kind']]
    if same:
        p['label'] = p['label'].replace('THE ', f'THE {["SECOND", "THIRD", "FOURTH", "FIFTH"][min(3, len(same) - 1)]} ', 1)

# too long -> drop the calmest 45 s windows (never the last 15 % of a source: arrest / admission / sentence come late)
cur = sum(length(p['keep']) for p in parts)
if cur > target:
    wins = []
    for p in parts:
        prot = L[p['src']] * 0.85
        for s, e in p['keep']:
            t = s
            while t < e:
                w = [t, min(e, t + 45)]; t += 45
                if w[0] < prot:
                    wins.append((heat(p['src'], *w) - (0.4 if p['kind'] in ('911', 'bodycam') else 0), p['src'], w[0], w[1]))
    wins.sort()
    drop = set()
    for sc, sid, s, e in wins:
        if cur <= target:
            break
        drop.add((sid, s, e)); cur -= e - s
    for p in parts:
        nk = []
        for s, e in p['keep']:
            t = s
            while t < e:
                w = (t, min(e, t + 45)); t += 45
                if (p['src'], *w) not in drop:
                    if nk and abs(nk[-1][1] - w[0]) < 0.01:
                        nk[-1][1] = w[1]
                    else:
                        nk.append(list(w))
        p['keep'] = nk
    parts = [p for p in parts if p['keep']]

chapters = []
for p in parts:
    for title, rx in CHAP:
        for x in TX[p['src']]:
            if re.search(rx, x['t'], re.I) and any(s <= x['s'] < e for s, e in p['keep']):
                if all(c['src'] != p['src'] or abs(x['s'] - c['at']) > 150 for c in chapters) and title not in [c['title'] for c in chapters]:
                    chapters.append({'src': p['src'], 'at': round(max(0, x['s'] - 2), 1), 'title': title, 'vo': '', 'quote': x['t'][:120]})
                break
order = [p['src'] for p in parts]
chapters.sort(key=lambda c: (order.index(c['src']), c['at']))

best = (0, parts[0]['src'], 0)
for p in parts:
    T = TX[p['src']]
    for i, x in enumerate(T):
        if x['s'] < min(60, L[p['src']] * 0.05):
            continue
        txt = ' '.join(y['t'] for y in T[i:i + 14] if y['s'] < x['s'] + 30)
        sc = len(HEAT.findall(txt)) * 3 + len(txt.split()) / 30
        if sc > best[0]:
            best = (sc, p['src'], x['s'])
hs = round(max(0, best[2] - 1), 1); hsrc = best[1]
hook = {'src': hsrc, 's': hs, 'e': round(min(L[hsrc], hs + 30), 1), 'text': 'HE HAS NO IDEA WHAT COMES NEXT',
        'quote': ' '.join(y['t'] for y in TX[hsrc] if hs <= y['s'] < hs + 30)[:300]}

E = {'sub': CASE.get('sub', 'mixed'), 'source_len': round(total, 1), 'target_len': round(target, 1),
     'parts': [{k: (v if k != 'keep' else [[round(s, 1), round(e, 1)] for s, e in v]) for k, v in p.items()} for p in parts],
     'hook': hook, 'intro_vo': '', 'title_card': '', 'chapters': chapters,
     'facts': {'charge': '', 'date': '', 'agency': '', 'subject': ''},
     'blur': [], 'marks': [], 'photos': [], 'map': {}, 'case_cards': [],
     # VO kitni (2026-12-07 naap: 13 top bodycam channels, 1 viral video each): narration median 6.5% of video (~1.5 min / 39 min),
     # ~5 blocks, pehle 2 min mein 0 s (hook = sirf asli footage). Is liye: hook ke BAAD chhota intro, har part card par 1 line,
     # zyada-tar chapters khamosh (sirf 2-3 par line), chhota outro. Total ≈ 5-8% of video.
     'vo_plan': {'intro_sec': 12, 'part_sec': 8, 'chapter_sec': 6, 'chapter_max': 3, 'outro_sec': 10, 'target_pct': 6.5,
                 'placement': 'after hook (never over the hook), part cards, 2-3 chapter cards, outro'}}
save_json(E, ep)
print(f'sub-niche {E["sub"]} | sources {fmt_t(total)} -> target {fmt_t(target)}')
for p in E['parts']:
    print(f"  part [{p['src']}] {p['label']}: {fmt_t(length(p['keep']))} in {len(p['keep'])} pieces")
print(f'hook  [{hsrc} {fmt_t(hs)}] "{hook["quote"][:110]}..."')
for c in chapters:
    print(f'chapter [{c["src"]} {fmt_t(c["at"])}] {c["title"]} — "{c["quote"][:70]}"')
print('\n⚠️  Claude: transcript parh ke hook + chapters CONFIRM karo, hook text apna likho (naam/shehar nahi), facts sirf pakke.')
print('   Bachay / bystander ke chehre, number plates, ghar ka number dikhe -> "blur" mein daalo.')
print('   Phir: python3 studio/tools/build.py', a.project, '--template', SUBNICHES.get(E['sub'], SUBNICHES['mixed'])['template'], '--preview 60')
