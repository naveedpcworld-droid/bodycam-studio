#!/usr/bin/env python3
"""PC check — sab zaroori cheezein installed hain? (Mac + Windows)

    python3 CHECK-MY-PC.py          (Windows: py CHECK-MY-PC.py)
    python3 CHECK-MY-PC.py --fix    jo ❌ hai woh khud install (ffmpeg, git, Node.js, python packages)
"""
import importlib, os, platform, shutil, subprocess, sys

OK, BAD, WARN = '✅', '❌', '⚠️ '
WIN = platform.system() == 'Windows'
bad = 0
FIX = '--fix' in sys.argv


def install(name):
    """Mac: Homebrew, Windows: winget. Install ke baad PATH refresh ke liye naya terminal lag sakta hai."""
    pk = {'ffmpeg': ('ffmpeg', 'Gyan.FFmpeg'), 'git': ('git', 'Git.Git'), 'node': ('node', 'OpenJS.NodeJS.LTS')}[name]
    if WIN:
        if not shutil.which('winget'):
            print(f'   ❌ winget nahi — {name} haath se install karo'); return
        cmd = ['winget', 'install', '-e', '--id', pk[1], '--accept-source-agreements', '--accept-package-agreements', '--silent']
    else:
        brew = shutil.which('brew') or next((b for b in ('/opt/homebrew/bin/brew', '/usr/local/bin/brew') if os.path.exists(b)), None)
        if not brew:
            print(f'   ❌ Homebrew nahi — pehle: /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'); return
        cmd = [brew, 'install', pk[0]]
    print(f'   ⏳ {name} install ho raha hai ...', flush=True)
    r = subprocess.run(cmd)
    print(f'   {"✅" if r.returncode == 0 else "❌"} {name} install {"ho gaya (naya terminal kholna pad sakta hai)" if r.returncode == 0 else "fail"}')


def line(ok, name, msg):
    global bad
    bad += 0 if ok else 1
    print(f'{OK if ok else BAD} {name:<16} {msg}')


print('\n=== 1. PROGRAMS ===')
line(sys.version_info >= (3, 9), 'python', sys.version.split()[0] + ('' if sys.version_info >= (3, 9) else '  -> 3.10+ chahiye'))
if FIX and not shutil.which('ffmpeg'):
    install('ffmpeg')
if FIX and not shutil.which('git'):
    install('git')
if FIX and not shutil.which('node'):
    install('node')
ff = shutil.which('ffmpeg')
line(bool(ff), 'ffmpeg', ff or ('winget install Gyan.FFmpeg' if WIN else 'brew install ffmpeg'))
if ff:
    flt = subprocess.run(['ffmpeg', '-hide_banner', '-filters'], capture_output=True, text=True).stdout
    for f in ('subtitles', 'loudnorm', 'boxblur', 'cropdetect'):
        line(f' {f} ' in flt, f'  ffmpeg {f}', 'ok' if f' {f} ' in flt else 'ye ffmpeg build adhoora hai (libass chahiye) — full build lagao')
line(bool(shutil.which('ffprobe')), 'ffprobe', shutil.which('ffprobe') or 'ffmpeg ke saath aata hai')
line(bool(shutil.which('git')), 'git', shutil.which('git') or 'https://git-scm.com')
nd = shutil.which('node')
line(bool(nd), 'node', (subprocess.run(['node', '-v'], capture_output=True, text=True).stdout.strip() if nd else
                        'DI Pro (Remotion) ke liye: https://nodejs.org LTS' + ('' if WIN else '  (Mac: brew install node)')))

print('\n=== 2. PYTHON PACKAGES ===')
for mod, pipn in [('yt_dlp', 'yt-dlp'), ('faster_whisper', 'faster-whisper'), ('edge_tts', 'edge-tts'), ('PIL', 'Pillow')]:
    try:
        m = importlib.import_module(mod)
        line(True, pipn, getattr(m, '__version__', '') or 'ok')
    except Exception:
        if FIX:
            print(f'   ⏳ pip install {pipn} ...', flush=True)
            subprocess.run([sys.executable, '-m', 'pip', 'install', '-U', pipn] + ([] if WIN else ['--break-system-packages']), capture_output=True)
            try:
                importlib.invalidate_caches(); importlib.import_module(mod); line(True, pipn, 'install ho gaya'); continue
            except Exception:
                pass
        line(False, pipn, f'{"py" if WIN else "python3"} -m pip install -U {pipn}')

print('\n=== 3. STUDIO ===')
root = os.path.dirname(os.path.abspath(__file__))
fonts = os.path.join(root, 'studio', 'assets', 'fonts')
line(os.path.isdir(fonts) and len(os.listdir(fonts)) >= 4, 'fonts', fonts)
lic = os.path.join(os.path.expanduser('~'), '.bc-studio', 'license.json')
print(f'{OK if os.path.exists(lic) else WARN} {"license":<16} ' +
      ('activated' if os.path.exists(lic) else 'abhi activate nahi — teacher se key lo: python3 tools/license.py activate BC-XXXX-XXXX-XXXX'))
lib = os.path.join(root, 'library', 'videos.csv')
print(f'{OK if os.path.exists(lib) else WARN} {"library":<16} ' + ('ready' if os.path.exists(lib) else 'license ke baad: python3 tools/license.py library'))
conf = os.path.join(root, 'studio', 'config.env')
print(f'{OK} {"voice":<16} ' + ('studio/config.env set' if os.path.exists(conf) else 'edge (FREE) default — keys ki zaroorat nahi'))
print('\n' + ('✅ Sab theek. Claude se kaho: "bodycam video banao"' if not bad else
              f'❌ {bad} cheezein theek karni hain' + (' — chalao: python3 CHECK-MY-PC.py --fix' if not FIX else ' (upar dekho)')))
