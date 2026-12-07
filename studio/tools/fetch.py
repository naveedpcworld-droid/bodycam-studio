#!/usr/bin/env python3
"""Step 1 — case ki har source (911 call, bodycam, dashcam, interrogation, court ...) download + transcript.

  python3 studio/tools/fetch.py <project> <youtube-url | local-file> --kind bodycam
  python3 studio/tools/fetch.py <project> <url> --kind 911                  # 911 audio (sirf awaaz ho to waveform video banti hai)
  python3 studio/tools/fetch.py <project> <url> --kind interrogation --section 600 4200   # sirf ye hissa (seconds)
  python3 studio/tools/fetch.py <project> --list                             # is case ki sources
  python3 studio/tools/fetch.py <project> --sub murder                       # case ka sub-niche set karo (length / template)

kinds (video mein isi tarteeb se aati hain): 911 dispatch cctv dashcam bodycam helicopter interrogation jail court sentencing briefing
Ek hi kind ki 2 videos (2 officers): dono baar --kind bodycam do — id khud bodycam, bodycam2 ... banti hai.
Writes studio/projects/<p>/sources/<id>.mp4 + <id>.tx.json, sources.json, transcript.txt (sab sources, [id mm:ss]).
Asli awaaz RAKHI jati hai. Competitor ki edited video kabhi source nahi (copyright) — sirf agency / raw / court original.
"""
import argparse, json, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (proj_dir, dur, save_json, load_json, tool_cmd, need_ffmpeg, has_audio, fmt_t, sources, KINDS,
                    SUBNICHES, h264_args, font)

ap = argparse.ArgumentParser()
ap.add_argument('project'); ap.add_argument('source', nargs='?')
ap.add_argument('--kind', choices=list(KINDS), default='bodycam')
ap.add_argument('--id', help='apna id (default = kind, kind2 ...)')
ap.add_argument('--model', default='small.en', help='faster-whisper model (base.en = 2x tez; Spanish: small)')
ap.add_argument('--cookies', metavar='BROWSER', help='YouTube "not a bot" aaye to: --cookies chrome (ya safari / edge / firefox)')
ap.add_argument('--section', nargs=2, type=float, metavar=('START', 'END'))
ap.add_argument('--list', action='store_true'); ap.add_argument('--sub', choices=list(SUBNICHES))
ap.add_argument('--remove', metavar='ID', help='source hatao')
a = ap.parse_args()
need_ffmpeg()
d = proj_dir(a.project); sd = os.path.join(d, 'sources'); os.makedirs(sd, exist_ok=True)
sj = os.path.join(d, 'sources.json'); S = load_json(sj, default=[])
cp = os.path.join(d, 'case.json'); CASE = load_json(cp, default={'sub': 'mixed'})

if a.sub:
    CASE['sub'] = a.sub; save_json(CASE, cp); print('✅ sub-niche:', a.sub, '—', SUBNICHES[a.sub]['name'])
if a.remove:
    S = [s for s in S if s['id'] != a.remove]; save_json(S, sj)
    for ext in ('.mp4', '.tx.json'):
        p = os.path.join(sd, a.remove + ext)
        if os.path.exists(p):
            os.remove(p)
    print('✅ removed', a.remove)
if a.list or (not a.source and (a.sub or a.remove)):
    for s in sources(d):
        f = os.path.join(sd, s['id'] + '.mp4')
        print(f"{s['id']:14s} {s['kind']:13s} {fmt_t(dur(f)) if os.path.exists(f) else '—':>8}  {s.get('title') or ''}  {s.get('url', '')}")
    print('sub-niche:', CASE.get('sub'))
    sys.exit()
if not a.source:
    sys.exit(__doc__)

old = next((s for s in S if s.get('source') == a.source), None)
if old:
    sid = old['id']
else:
    sid = a.id or a.kind
    n = 2
    while any(s['id'] == sid for s in S):
        sid = f'{a.id or a.kind}{n}'; n += 1
    if not sid.replace('-', '').replace('_', '').isalnum():
        sys.exit('❌ id sirf letters/numbers')
src = os.path.join(sd, sid + '.mp4')


def audio_only_video(audio, out, label):
    """911 / dispatch audio -> dark screen + waveform + badge (captions build.py lagata hai)."""
    from PIL import Image, ImageDraw, ImageFont
    bg = out + '.png'; W, H = 1280, 720
    im = Image.new('RGB', (W, H), (10, 12, 16)); dr = ImageDraw.Draw(im)
    f = ImageFont.truetype(font('bold'), 64) if font('bold') else ImageFont.load_default()
    tw = dr.textlength(label, font=f)
    dr.rounded_rectangle([W / 2 - tw / 2 - 30, 90, W / 2 + tw / 2 + 30, 180], 14, fill=(200, 16, 30))
    dr.text((W / 2 - tw / 2, 96), label, font=f, fill='white')
    im.save(bg)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', bg, '-i', audio, '-filter_complex',
                        '[1:a]aformat=channel_layouts=mono,showwaves=s=1100x220:mode=cline:rate=30:colors=0xF0F0F0[w];'
                        '[0:v][w]overlay=90:300:shortest=1,format=yuv420p[v]', '-map', '[v]', '-map', '1:a', *h264_args('low'),
                        '-c:a', 'aac', '-b:a', '160k', '-shortest', out], capture_output=True, text=True)
    os.remove(bg)
    if r.returncode:
        sys.exit('❌ 911 waveform video fail:\n' + r.stderr[-500:])


def has_video(p):
    return bool(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=index', '-of', 'csv=p=0', p],
                               capture_output=True, text=True).stdout.strip())


if not os.path.exists(src):
    info = {'id': sid, 'kind': a.kind, 'label': KINDS[a.kind], 'source': a.source, 'order': len(S)}
    raw = os.path.join(sd, sid + '.raw')
    if a.source.startswith('http'):
        meta = subprocess.run([*tool_cmd('yt-dlp'), '--no-warnings', '--skip-download', '-J',
                               *(['--cookies-from-browser', a.cookies] if a.cookies else []), a.source], capture_output=True, text=True).stdout
        try:
            m = json.loads(meta)
            info.update(title=m.get('title'), channel=m.get('channel'), channel_id=m.get('channel_id'), url=a.source,
                        views=m.get('view_count'), duration=m.get('duration'), upload_date=m.get('upload_date'), yt_id=m.get('id'))
        except Exception:
            info['url'] = a.source
        sec = ['--download-sections', f'*{a.section[0]:.0f}-{a.section[1]:.0f}', '--force-keyframes-at-cuts'] if a.section else []
        fmt = 'ba/b' if a.kind in ('911', 'dispatch') else 'bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080]/b'
        r = subprocess.run([*tool_cmd('yt-dlp'), '-q', '--no-warnings', '-f', fmt, '--merge-output-format', 'mp4', *sec,
                            *(['--cookies-from-browser', a.cookies] if a.cookies else []), '-o', raw + '.%(ext)s', a.source],
                           capture_output=True, text=True)
        got = [f for f in os.listdir(sd) if f.startswith(sid + '.raw.') and not f.endswith('.part')]
        if not got:
            hint = '\n👉 YouTube bot-check: dobara chalao --cookies chrome (browser mein YouTube login ho)' if 'not a bot' in r.stderr else ''
            sys.exit(f'❌ download fail:\n{r.stderr[-600:]}{hint}')
        rawf = os.path.join(sd, got[0])
        if a.section:
            info['section'] = a.section
    else:
        if not os.path.exists(a.source):
            sys.exit(f'❌ file nahi mili: {a.source}')
        rawf = raw + os.path.splitext(a.source)[1]; shutil.copy(a.source, rawf)
        info['title'] = os.path.basename(a.source)
    if not has_audio(rawf):
        os.remove(rawf); sys.exit('❌ is source mein awaaz nahi — bodycam ki asli awaaz zaroori hai. Doosri copy lo.')
    if has_video(rawf):
        os.replace(rawf, src)
    else:
        print('sirf awaaz hai -> waveform video bana rahe hain', flush=True)
        audio_only_video(rawf, src, info['label']); os.remove(rawf); info['audio_only'] = True
    S = [s for s in S if s['id'] != sid] + [info]
    save_json(S, sj)
print('source:', sid, f'({a.kind})', src, fmt_t(dur(src)), flush=True)

txp = os.path.join(sd, sid + '.tx.json')
if not os.path.exists(txp):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit('❌ faster-whisper nahi hai: pip3 install -U faster-whisper')
    model = a.model if not (CASE.get('sub') == 'spanish' and a.model.endswith('.en')) else 'small'
    print(f'transcribing with {model} ... (lambi video = thora waqt)', flush=True)
    m = WhisperModel(model, device='cpu', compute_type='int8', cpu_threads=os.cpu_count() or 4)
    segs, _ = m.transcribe(src, word_timestamps=True, vad_filter=True)
    out = []
    for s in segs:
        out.append({'s': round(s.start, 2), 'e': round(s.end, 2), 't': s.text.strip(),
                    'w': [[round(w.start, 2), round(w.end, 2), w.word] for w in (s.words or [])]})
        if len(out) % 100 == 0:
            print(f'  {fmt_t(s.end)} transcribed', flush=True)
    save_json(out, txp)

with open(os.path.join(d, 'transcript.txt'), 'w', encoding='utf-8') as f:
    for s in sources(d):
        if not os.path.exists(s['tx']):
            continue
        f.write(f"\n===== {s['id']} ({s['kind']}) {s.get('title') or ''} =====\n")
        for x in load_json(s['tx']):
            f.write(f"[{s['id']} {fmt_t(x['s'])}] {x['t']}\n")
print('transcript:', os.path.join(d, 'transcript.txt'))
print('Aur source? (911 / interrogation / court) -> phir fetch.py ... --kind <kind>.  Sab aa gayi: python3 studio/tools/plan.py', a.project)
