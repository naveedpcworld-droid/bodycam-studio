#!/usr/bin/env python3
"""Step 3 (optional) — narrator lines from edit.json (intro_vo + chapters[].vo) -> studio/projects/<p>/vo/*.mp3

  python3 studio/tools/voice.py <project>                     # provider: config.env VOICE_PROVIDER (default edge = FREE)
  python3 studio/tools/voice.py <project> --provider ai33
  python3 studio/tools/voice.py --test edge "Testing one two"  # key / voice check -> temp file

Providers (keys sirf student ki apni studio/config.env mein):
  edge        FREE, koi key nahi. en-US-AndrewMultilingualNeural (default) | en-US-BrianMultilingualNeural ...
              edge-tts >= 7.3 chahiye:  pip3 install -U edge-tts
  ai33        ai33.pro (ElevenLabs voices sasti). AI33_KEY, AI33_VOICE
  ai84        ai84.pro. AI84_KEY, AI84_VOICE, AI84_MODEL
  elevenlabs  ElevenLabs direct. ELEVENLABS_KEY, ELEVENLABS_VOICE, ELEVENLABS_MODEL
Bodycam / 911 / court ki asli awaaz kabhi mute nahi hoti — VO sirf intro / section / chapter cards par aati hai.
"""
import argparse, json, os, subprocess, sys, tempfile, time, urllib.error, urllib.request, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import proj_dir, load_json, dur, cfg, tool_cmd

UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'
C = cfg()


def need(k, prov):
    if not C.get(k):
        sys.exit(f'❌ {prov}: {k} studio/config.env mein nahi hai (python3 studio/tools/setup.py chalao)')
    return C[k]


def http_json(req, timeout=60):
    return json.load(urllib.request.urlopen(req, timeout=timeout))


def tts_edge(text, out, voice):
    for _ in range(3):   # edge kabhi kabhi "NoAudioReceived" deta hai — retry
        r = subprocess.run([*tool_cmd('edge-tts', 'edge_tts'), '--voice', voice or C.get('EDGE_VOICE') or 'en-US-AndrewMultilingualNeural',
                            '--rate', C.get('EDGE_RATE', '+0%'), '--text', text, '--write-media', out], capture_output=True, text=True)
        if r.returncode == 0:
            break
        time.sleep(3)
    if r.returncode != 0:
        sys.exit(f'❌ edge-tts fail (pip3 install -U edge-tts): {r.stderr[-300:]}')


def tts_ai33(text, out, voice):
    key = need('AI33_KEY', 'ai33'); voice = voice or need('AI33_VOICE', 'ai33')
    bnd = uuid.uuid4().hex; body = b''
    for k, v in {'text': text, 'voice_id': voice, 'speed': C.get('AI33_SPEED', '1.0')}.items():
        body += f'--{bnd}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    body += f'--{bnd}--\r\n'.encode()
    hdr = {'xi-api-key': key, 'User-Agent': UA}
    task = None
    for i in range(5):
        try:
            r = urllib.request.Request('https://api.ai33.pro/v3/text-to-speech', data=body, method='POST',
                                       headers={**hdr, 'Content-Type': f'multipart/form-data; boundary={bnd}'})
            task = http_json(r, 180).get('task_id'); break
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                sys.exit(f'❌ ai33 key rejected ({e.code})')
            time.sleep(5 * (i + 1))
    if not task:
        sys.exit('❌ ai33 submit failed')
    for _ in range(120):
        time.sleep(3)
        try:
            dd = http_json(urllib.request.Request(f'https://api.ai33.pro/v3/task/{task}', headers=hdr)).get('data', {})
        except (urllib.error.URLError, TimeoutError, ValueError):
            continue
        if dd.get('status') == 'done':
            url = (dd.get('metadata') or {}).get('audio_url')
            open(out, 'wb').write(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=300).read())
            return
        if dd.get('status') == 'failed':
            sys.exit(f'❌ ai33 task failed: {dd.get("error_message") or dd}')
    sys.exit('❌ ai33 timeout')


def tts_ai84(text, out, voice):
    key = need('AI84_KEY', 'ai84'); voice = voice or C.get('AI84_VOICE') or 'onwK4e9ZLuTAKqWW03F9'
    hdr = {'xi-api-key': key, 'User-Agent': UA, 'Content-Type': 'application/json'}
    body = json.dumps({'text': text, 'voice_id': voice, 'model_id': C.get('AI84_MODEL', 'eleven_multilingual_v2')}).encode()
    try:
        r = http_json(urllib.request.Request('https://api.ai84.pro/v2/text-to-speech/async', data=body, method='POST', headers=hdr))
    except urllib.error.HTTPError as e:
        sys.exit(f'❌ ai84 rejected ({e.code})')
    job = r.get('job_id')
    if not job:
        sys.exit(f'❌ ai84: {r.get("error") or r.get("message") or r}')
    delay = 2.0
    for _ in range(150):
        time.sleep(delay); delay = min(delay * 1.35, 8)
        try:
            j = http_json(urllib.request.Request(f'https://api.ai84.pro/v2/text-to-speech/async/{job}', headers=hdr)).get('job') or {}
        except (urllib.error.URLError, TimeoutError, ValueError):
            continue
        if j.get('status') == 'done':
            open(out, 'wb').write(urllib.request.urlopen(urllib.request.Request(j['audioUrl'], headers={'User-Agent': UA}), timeout=300).read())
            return
        if j.get('status') == 'failed':
            sys.exit(f'❌ ai84 job failed: {j.get("errorMessage")}')
    sys.exit('❌ ai84 timeout')


def tts_elevenlabs(text, out, voice):
    key = need('ELEVENLABS_KEY', 'elevenlabs'); voice = voice or need('ELEVENLABS_VOICE', 'elevenlabs')
    body = json.dumps({'text': text, 'model_id': C.get('ELEVENLABS_MODEL', 'eleven_multilingual_v2'),
                       'voice_settings': {'stability': 0.5, 'similarity_boost': 0.75}}).encode()
    r = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_128', data=body,
                               method='POST', headers={'xi-api-key': key, 'Content-Type': 'application/json', 'Accept': 'audio/mpeg'})
    try:
        open(out, 'wb').write(urllib.request.urlopen(r, timeout=300).read())
    except urllib.error.HTTPError as e:
        sys.exit(f'❌ elevenlabs rejected ({e.code})')


def speak(prov, text, out, voice=None):
    f = {'edge': tts_edge, 'ai33': tts_ai33, 'ai84': tts_ai84, 'elevenlabs': tts_elevenlabs}.get(prov)
    if not f:
        sys.exit(f'❌ unknown voice provider {prov} (edge | ai33 | ai84 | elevenlabs)')
    f(text, out, voice)
    if not os.path.exists(out) or os.path.getsize(out) < 2000:
        sys.exit(f'❌ {prov}: khali audio {out}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('project', nargs='?'); ap.add_argument('--provider'); ap.add_argument('--voice')
    ap.add_argument('--test', nargs=2, metavar=('PROVIDER', 'TEXT'))
    a = ap.parse_args()
    if a.test:
        tp = os.path.join(tempfile.gettempdir(), 'bc_voice_test.mp3')
        speak(a.test[0], a.test[1], tp, a.voice); print('ok ->', tp, f'{dur(tp):.1f}s'); sys.exit()
    if not a.project:
        sys.exit(__doc__)
    d = proj_dir(a.project)
    E = load_json(os.path.join(d, 'edit.json'))
    prov = a.provider or C.get('VOICE_PROVIDER') or 'edge'
    blocks = ([('intro', E.get('intro_vo', ''))] + [(f'part{i + 1:02d}', p.get('vo', '')) for i, p in enumerate(E.get('parts', []))] +
              [(f'ch{i + 1:02d}', c.get('vo', '')) for i, c in enumerate(E.get('chapters', []))] +
              [(f'sc{i + 1:02d}', c.get('vo', '')) for i, c in enumerate(E.get('scenes', []))] +
              [('outro', E.get('outro_vo', ''))])
    blocks = [(i, t.strip()) for i, t in blocks if t and t.strip()]
    if not blocks:
        sys.exit('ℹ️  edit.json mein koi VO line nahi (intro_vo / parts[].vo / chapters[].vo / outro_vo) — VO ke baghair bhi video banti hai.')
    os.makedirs(os.path.join(d, 'vo'), exist_ok=True)
    for bid, text in blocks:
        out = os.path.join(d, 'vo', bid + '.mp3'); stamp = out + '.txt'; sig = f'{prov}|{a.voice}|{text}'
        if os.path.exists(out) and os.path.exists(stamp) and open(stamp, encoding='utf-8').read() == sig:
            continue
        speak(prov, text, out, a.voice)
        open(stamp, 'w', encoding='utf-8').write(sig)
        print(f'{bid}: {dur(out):.1f}s ({prov})', flush=True)
    print(f'✅ {len(blocks)} VO blocks. NEXT: python3 studio/tools/build.py {a.project} --template B01')
