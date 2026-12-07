#!/usr/bin/env python3
"""OPTIONAL — narrator lines (intro_vo, parts[].vo, chapters[].vo, outro_vo) kisi aur AI se likhwao (DeepSeek waghera).

  python3 studio/tools/script.py <project>             # config.env ka SCRIPT_PROVIDER use hota hai
  python3 studio/tools/script.py <project> --dry       # sirf prompt dikhao, API call nahi

SCRIPT_PROVIDER (studio/config.env, `setup.py --set`):
  claude      (default) — koi API nahi; Claude Code khud edit.json mein lines likhta hai (studio/CLAUDE.md)
  openrouter  — SCRIPT_API_KEY = apni OpenRouter key   · SCRIPT_MODEL default deepseek/deepseek-chat-v3.1
  deepseek    — SCRIPT_API_KEY = apni DeepSeek key     · SCRIPT_MODEL default deepseek-chat
  custom      — koi bhi OpenAI-compatible: SCRIPT_BASE_URL (…/v1) + SCRIPT_API_KEY + SCRIPT_MODEL
Input = sirf transcript + edit.json ki pakki facts. Jo transcript mein nahi woh likhna mana.
Kitni lines / kitne second: edit.json `vo_plan` (plan.py competitors ke naap se bharta hai).
"""
import argparse, json, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import proj_dir, cfg, load_json, save_json, fmt_t

BASES = {'openrouter': ('https://openrouter.ai/api/v1', 'deepseek/deepseek-chat-v3.1'),
         'deepseek': ('https://api.deepseek.com/v1', 'deepseek-chat')}

ap = argparse.ArgumentParser(); ap.add_argument('project'); ap.add_argument('--dry', action='store_true')
a = ap.parse_args()
C = cfg(); prov = (C.get('SCRIPT_PROVIDER') or 'claude').lower()
d = proj_dir(a.project); E = load_json(os.path.join(d, 'edit.json'))
tx = open(os.path.join(d, 'transcript.txt'), encoding='utf-8').read()
VP = E.get('vo_plan') or {}
WPS = 2.6                                                   # narrator words per second
W = lambda k, dflt: int(VP.get(k, dflt) * WPS)
parts, chap = E.get('parts', []), E.get('chapters', [])
pctx = '\n'.join(f'- part {i + 1}: {p["label"]} (source {p["src"]})' for i, p in enumerate(parts))
cctx = '\n'.join(f'- chapter {i + 1} [{c["src"]} {fmt_t(c["at"])}]: {c["title"]}' for i, c in enumerate(chap))
prompt = f"""You write the narrator lines for a YouTube police-footage video (original 911 / bodycam / dashcam / interrogation / court
audio is the main thing — the narrator only adds short context between parts, like the top channels in this niche).
Facts you may use = ONLY what is in the transcript and the FACTS below. Never invent names, dates, places, motives, charges,
verdicts, injuries or evidence. No real names of private people (say "the man", "the officer", "the caller").
Tone: calm, tense, true-crime documentary; short sentences; present tense; one hook question at most.

FACTS: {json.dumps(E.get('facts', {}))}
PARTS (a section card comes before each):
{pctx}
CHAPTERS:
{cctx}

Write JSON only:
{{"intro_vo": "about {W('intro_sec', 12)} words: what happened and why it matters, end with a hook",
 "parts": [{{"n": 1, "vo": "about {W('part_sec', 8)} words: what this source is and what we are about to see"}}, ...one per part...],
 "chapters": [{{"n": 1, "vo": "about {W('chapter_sec', 6)} words for at most {VP.get('chapter_max', 3)} chapters, EMPTY string for all others (top channels narrate only ~6% of the video)"}}, ...one per chapter...],
 "outro_vo": "about {W('outro_sec', 10)} words: what the footage shows at the end (no outcome unless the transcript says it)"}}

TRANSCRIPT ([source mm:ss] lines):
{tx[:60000]}"""

if prov == 'claude' or a.dry:
    if a.dry:
        print(prompt[:3000] + '\n…'); sys.exit(0)
    sys.exit('ℹ️  SCRIPT_PROVIDER=claude (default): Claude Code khud edit.json mein intro_vo / parts[].vo / chapters[].vo / outro_vo '
             'likhe (lambai: edit.json vo_plan). Doosra AI chahiye to: setup.py --set SCRIPT_PROVIDER=openrouter SCRIPT_API_KEY=...')

key = C.get('SCRIPT_API_KEY') or sys.exit('❌ SCRIPT_API_KEY nahi — setup.py --set SCRIPT_API_KEY=<apni key>')
base, model = BASES.get(prov, (C.get('SCRIPT_BASE_URL', '').rstrip('/'), ''))
if not base:
    sys.exit('❌ custom provider ke liye SCRIPT_BASE_URL chahiye (…/v1)')
model = C.get('SCRIPT_MODEL') or model or sys.exit('❌ SCRIPT_MODEL batao')
body = {'model': model, 'messages': [{'role': 'user', 'content': prompt}], 'max_tokens': 4000, 'temperature': 0.5}
txt, err = '', 'khali jawab'
for i in range(3):
    try:
        r = urllib.request.Request(base + '/chat/completions', data=json.dumps(body).encode(),
                                   headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'})
        txt = json.load(urllib.request.urlopen(r, timeout=300))['choices'][0]['message'].get('content') or ''
        if txt:
            break
    except Exception as e:
        err = e
if not txt:
    sys.exit(f'❌ {prov} se jawab nahi aaya: {err}')
m = re.findall(r'\{.*\}', txt, re.S)
try:
    J = json.loads(m[-1])
except Exception:
    sys.exit('❌ jawab JSON nahi tha — dobara chalao ya Claude se likhwao.')
E['intro_vo'] = J.get('intro_vo', E.get('intro_vo', ''))
E['outro_vo'] = J.get('outro_vo', E.get('outro_vo', ''))
for key_, L in (('parts', parts), ('chapters', chap)):
    for c in J.get(key_, []):
        try:
            n = int(c.get('n', 0)) - 1
        except Exception:
            continue
        if 0 <= n < len(L):
            L[n]['vo'] = c.get('vo', '')
save_json(E, os.path.join(d, 'edit.json'))
print(f'✅ {prov}/{model}: intro + {sum(1 for p in parts if p.get("vo"))} part + {sum(1 for c in chap if c.get("vo"))} chapter lines + outro -> edit.json')
print('Claude: lines parho — koi baat transcript mein nahi to hatao. Phir: python3 studio/tools/voice.py', a.project)
