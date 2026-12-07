#!/usr/bin/env python3
"""Step 6 — YouTube title options + description (with real chapter timestamps) + tags -> out/metadata.md

  python3 studio/tools/metadata.py <project>

Facts edit.json ke "facts" se aate hain (charge / date / agency / subject). Jo khali hai woh likha hi nahi jata —
koi crime ya role guess NAHI hota. Titles mein koi naam / shehar / case naam nahi (channel rule).
Claude: ye draft hai — transcript parh kar 1-2 titles apne behtar likho, phir student ko do.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import proj_dir, load_json, fmt_t, cfg

d = proj_dir(sys.argv[1] if len(sys.argv) > 1 else sys.exit(__doc__))
E = load_json(os.path.join(d, 'edit.json'))
TL = load_json(os.path.join(d, 'out', 'timeline.json'), default={})
if not TL:
    sys.exit('❌ pehle build.py chalao (out/timeline.json chahiye).')
if TL.get('preview'):
    print('⚠️  ye PREVIEW build ka timeline hai — final build ke baad dobara chalao.')
F = E.get('facts') or {}
charge = (F.get('charge') or '').strip()
subj = (F.get('subject') or 'suspect').strip().lower()
S = {'man': 'He', 'woman': 'She', 'boy': 'He', 'girl': 'She', 'teen': 'The Teen'}.get(subj, 'The Suspect')
OBJ = {'He': 'Him', 'She': 'Her'}.get(S, 'Them')
POS = {'He': 'His', 'She': 'Her'}.get(S, 'Their')
def tc(t):   # Title Case jo "Doesn't" ko "Doesn'T" na banaye
    return ' '.join(w[:1].upper() + w[1:].lower() if w[:1].isalpha() else w[:2].upper() + w[2:].lower() if w[:1] in '"\'' else w for w in t.split())


noun = subj.title() if subj in ('man', 'woman', 'teen', 'boy', 'girl') else 'Suspect'
hook = (E.get('hook') or {}).get('text', '').strip()
sub = E.get('sub', 'mixed')
T = {
    'murder': [f'{S} Has No Idea The Police Already Know Everything', f'{noun} Calls 911 — Then The Bodycam Shows What Really Happened',
               f'Killer Thinks {S}\'s Going Home', 'From 911 Call To Sentencing: The Full Case'],
    'interrogation': [f'{noun} Realizes The Cops Already Know', f'Bodycam To Interrogation: {S} Thinks {S} Can Talk Out Of It'],
    'court': ['Killer Reacts To Life Sentence', f'{noun} Laughs In Court — Then The Judge Speaks'],
    'dui': [f'Cocky Driver Thinks {S} Can Talk Out Of A DUI', f'{noun} Fails Every Test — Still Says "I\'m Fine"'],
    'chase': ['Suspect Thinks He Can Outrun The Police', 'Police Chase Ends The Only Way It Could'],
    'karen': [f'Entitled {noun} Thinks The Rules Don\'t Apply', 'When Cops Lose ALL Patience With An Entitled Customer'],
    'sovereign': ['"I\'m Not Driving, I\'m Traveling" — Sovereign Citizen Learns Fast', 'Sovereign Citizen Tries To Lecture The Officer'],
    'audit': ['Cop Embarrasses Himself On Camera', 'Officer Didn\'t Know His Bodycam Was Recording This'],
    'shooting': ['Bodycam Shows The Moment Everything Changed', f'{noun} Refuses Every Command — Bodycam Shows What Happens Next'],
    'jail': ['Inmate Thinks He Runs The Booking Room', 'Back-To-Back Full Intakes Go Wrong'],
}.get(sub, [])
titles = T + [f'{noun} Thinks {S} Can Talk {POS} Way Out', 'Bodycam: The Moment It All Falls Apart']
if hook:
    titles.insert(0, tc(hook))
titles = [re.sub(r'\s+', ' ', t)[:100] for t in titles]

chaps = TL.get('chapters', [])
lines, seen = ['0:00 Intro'], set()
for c in chaps:
    if c['at'] >= 10 and c['title'] not in seen:
        seen.add(c['title']); lines.append(f'{fmt_t(c["at"])} {tc(c["title"])}')
if len(lines) < 3:
    lines = []                                  # YouTube needs 3+ chapters, first at 0:00, each >= 10 s
desc = []
kinds = sorted({s['kind'] for s in TL.get('sources', [])})
desc.append('Real police footage (' + ', '.join(kinds or ['bodycam']) + ') with the original audio, subtitles and context. No re-enactment.')
if charge:
    desc.append(f'Case type: {charge}.')
if F.get('agency'):
    desc.append(f'Agency: {F["agency"]}.')
if F.get('date'):
    desc.append(f'Date of incident: {F["date"]}.')
src_ch = sorted({s['channel'] for s in TL.get('sources', []) if s.get('channel')})
if src_ch:
    desc.append('Original footage released by: ' + ', '.join(src_ch) + ' (public record).')
desc.append('Everyone is presumed innocent until proven guilty in a court of law. Shown for education and public interest.')
if lines:
    desc += ['', 'Chapters:'] + lines
desc += ['', '#bodycam #police #truecrime']
tags = ['bodycam', 'body cam footage', 'police bodycam', 'police', 'true crime', 'arrest', 'officer'] + \
       {'dui': ['dui arrest', 'traffic stop'], 'chase': ['police chase', 'pursuit'], 'karen': ['karen', 'entitled'],
        'sovereign': ['sovereign citizen'], 'audit': ['first amendment audit'], 'shooting': ['officer involved shooting'],
        'court': ['sentencing', 'courtroom'], 'murder': ['murder case', '911 call'], 'jail': ['jail booking'],
        'interrogation': ['interrogation']}.get(sub, []) + ([charge.lower()] if charge else [])

out = os.path.join(d, 'out', 'metadata.md')
with open(out, 'w', encoding='utf-8') as f:
    f.write('# Title options (koi naam / shehar nahi)\n' + '\n'.join(f'{i + 1}. {t}' for i, t in enumerate(titles)))
    f.write('\n\n# Description\n' + '\n'.join(desc))
    f.write('\n\n# Tags\n' + ', '.join(tags) + '\n')
    f.write('\n# Claude: competitor-style titles\n'
            'library/TITLE-DNA.md (is sub-niche ke viral formulas) + library/VIRAL-KEYWORDS.md parho aur is case ke liye 5 aur titles likho:\n'
            'kirdaar (Karen / Cop / Deputy / Mom / Teen / Driver / Sovereign...) + power phrase (Has No Idea, Thinks He\'s Going Home,\n'
            'Realizes, Loses It...). 9-12 lafz, sirf transcript ki pakki baat, gaali ho to star (*). Sab se best upar rakho.\n')
print(open(out, encoding='utf-8').read())
print('✅', out)
