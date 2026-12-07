#!/usr/bin/env python3
"""Student ki apni settings / keys -> studio/config.env (sirf is PC par, git mein kabhi nahi jati).

  python3 studio/tools/setup.py                          # sawal pooch ke (pehli dafa)
  python3 studio/tools/setup.py --set VOICE_PROVIDER=ai33 AI33_KEY=sk_... AI33_VOICE=...   # Claude ke liye
  python3 studio/tools/setup.py --show                   # kya set hai (keys chhupi hui)

Purani settings KABHI overwrite nahi hoti — sirf jo key di wohi badalti hai.
VOICE_PROVIDER: edge (FREE, default) | ai33 | ai84 | elevenlabs
  AI33 Pro: ai33.pro -> Dashboard -> API Key (AI33_KEY) · Voices page -> Voice ID (AI33_VOICE)
SCRIPT_PROVIDER: claude (default, Claude Code likhta hai) | openrouter | deepseek | custom  (+ SCRIPT_API_KEY / SCRIPT_MODEL / SCRIPT_BASE_URL)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import STUDIO

CONF = os.path.join(STUDIO, 'config.env')
KNOWN = ['VOICE_PROVIDER', 'EDGE_VOICE', 'EDGE_RATE', 'AI33_KEY', 'AI33_VOICE', 'AI33_SPEED', 'AI84_KEY', 'AI84_VOICE',
         'AI84_MODEL', 'ELEVENLABS_KEY', 'ELEVENLABS_VOICE', 'ELEVENLABS_MODEL', 'CHANNEL_NAME',
         'SCRIPT_PROVIDER', 'SCRIPT_API_KEY', 'SCRIPT_BASE_URL', 'SCRIPT_MODEL']
SECRET = ('KEY',)


def read():
    lines, vals = [], {}
    if os.path.exists(CONF):
        lines = open(CONF, encoding='utf-8').read().splitlines()
        for ln in lines:
            s = ln.strip()
            if s and not s.startswith('#') and '=' in s:
                k, v = s.split('=', 1); vals[k.strip()] = v.strip()
    return lines, vals


def write(updates):
    lines, _ = read()
    done = set()
    for i, ln in enumerate(lines):
        s = ln.strip()
        if s and not s.startswith('#') and '=' in s:
            k = s.split('=', 1)[0].strip()
            if k in updates:
                lines[i] = f'{k}={updates[k]}'; done.add(k)
    if not lines:
        lines = ['# Bodycam Studio — MERI apni settings (sirf is PC par, kabhi share/upload mat karna)']
    lines += [f'{k}={v}' for k, v in updates.items() if k not in done]
    tmp = CONF + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    try:
        os.chmod(tmp, 0o600)
    except OSError:
        pass
    os.replace(tmp, CONF)


def mask(k, v):
    return (v[:4] + '…' + v[-3:]) if any(x in k for x in SECRET) and len(v) > 8 else v


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--show']:
        _, v = read()
        for k in sorted(v):
            print(f'{k} = {mask(k, v[k])}')
        print('(voice provider:', v.get('VOICE_PROVIDER', 'edge — FREE default') + ')')
    elif a[:1] == ['--set']:
        up = {}
        for kv in a[1:]:
            if '=' not in kv:
                sys.exit(f'❌ KEY=VALUE chahiye: {kv}')
            k, val = kv.split('=', 1); k = k.strip().upper()
            if k not in KNOWN:
                sys.exit(f'❌ unknown setting {k}. Allowed: {", ".join(KNOWN)}')
            up[k] = val.strip().strip('"')
        write(up)
        print('✅ saved:', ', '.join(f'{k}={mask(k, v)}' for k, v in up.items()))
    elif not a:
        _, cur = read()
        print('Voice-over (sirf intro / chapter cards ke liye — bodycam ki asli awaaz hamesha rehti hai):')
        print('  1) edge  — FREE, koi key nahi (default)\n  2) ai33\n  3) ai84\n  4) elevenlabs')
        ch = input(f'number [{cur.get("VOICE_PROVIDER", "edge")}]: ').strip()
        prov = {'1': 'edge', '2': 'ai33', '3': 'ai84', '4': 'elevenlabs'}.get(ch, cur.get('VOICE_PROVIDER', 'edge'))
        up = {'VOICE_PROVIDER': prov}
        if prov != 'edge':
            P = prov.upper()
            k = input(f'{P}_KEY (Enter = purani rakho): ').strip()
            if k:
                up[f'{P}_KEY'] = k
            vid = input(f'{P}_VOICE id (Enter = purani/default): ').strip()
            if vid:
                up[f'{P}_VOICE'] = vid
        write(up)
        print('✅ saved in studio/config.env. Check: python3 studio/tools/voice.py --test', prov, '"Testing one two"')
    else:
        sys.exit(__doc__)
