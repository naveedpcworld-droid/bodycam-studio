# 🚔 Bodycam Studio

Police **bodycam / 911 / dashcam / interrogation / court** footage → YouTube-ready long video, ek case ki poori kahani:
asli awaaz + burned captions + cold-open hook + section cards (THE 911 CALL → THE BODYCAM → THE INTERROGATION → THE COURTROOM)
+ chapter cards + blur + template look + thumbnail prompt + title/description. **12 sub-niches** (murder, DUI, chases, Karens,
sovereign citizens, audits, shootings, jail, court, interrogation, mixed, Spanish).

## Setup (ek dafa — Claude khud karta hai)
1. Ye folder Claude Code mein kholo.
2. Claude se kaho: **"setup karo"** → woh `python3 CHECK-MY-PC.py` chala kar jo missing hai install karega:
   - Mac: `brew install ffmpeg` · Windows: `winget install Gyan.FFmpeg`
   - `python3 -m pip install -U yt-dlp faster-whisper edge-tts Pillow`
3. **License key** lo — key page par apni course wali email daalo:
   https://bodycam-studio-license.naveedpcworld.workers.dev/get
   phir Claude ko do: `python3 tools/license.py activate BC-XXXX-XXXX-XXXX` — ek key = ek PC.
4. Library: `python3 tools/license.py library`

## Voice-over + script (optional)
**Voice:** default **edge = FREE** (koi key nahi). Behtar awaaz chahiye to **AI33 Pro** (ElevenLabs wali awaazein, sasti):
1. ai33.pro par account banao → Dashboard → **API Key** copy
2. Voices page se pasand ki awaaz ka **Voice ID** copy
3. Claude ko do — woh chalata hai: `python3 studio/tools/setup.py --set VOICE_PROVIDER=ai33 AI33_KEY=<key> AI33_VOICE=<voice id>`
   (check: `python3 studio/tools/voice.py --test ai33 "Testing one two"`)

**Script / commentary lines:** default Claude Code khud likhta hai. DeepSeek (ya koi aur AI) se likhwani hon to apni key:
`setup.py --set SCRIPT_PROVIDER=openrouter SCRIPT_API_KEY=<openrouter key>` (ya `deepseek`, ya `custom` + `SCRIPT_BASE_URL`) → `python3 studio/tools/script.py <project>`
Commentary kitni aur kahan — competitors ke naap se (`plan.py` khud `vo_plan` rakhta hai). Keys sirf `studio/config.env` mein, kabhi share nahi.

## Video banana
Claude se kaho: **"bodycam video banao"**. Woh poochega: sub-niche, case (link ya khud dhoonde), template, length.
Baqi sab Claude chalata hai: `fetch (har source) → plan → (voice) → build → thumbnail → metadata`.

Output: `studio/projects/<naam>/out/FINAL.mp4` + `out/thumb/` + `out/metadata.md`

## Templates
`studio/templates/ALL-TEMPLATES.jpg` — 17 looks (B01-B12 + DI01-DI05): raw white, yellow pop, bodycam camera UI, case doc (map +
case cards), evidence marks, desktop files, case-file panel, red frame, Shorts 9:16, dashcam chase, courtroom, investigation desk.
**Dr Insanity level (DI01-DI05):** cold open → channel sting → satellite aerial + asli 911 (waveform) → bodycam / dashcam / heli /
CCTV / court, naam tags, [ACTUAL FOOTAGE] tags, akhbar ki kataran, laal time-jump, evidence table, desktop case notes.
Pehle `studio/tools/gather.py` case ke saare hisse dhoondta hai (agency / DA / court originals) — **GATE pass na ho to woh case DI mein nahi banta.**
Headlines / tareekhein / sazaa Claude EGO Lite browser se scrape karta hai (kuch khud se nahi).

Apna template banana: `studio/docs/TEMPLATES.md`.

## Thumbnail
Viral DNA license wali library mein aata hai: `library/THUMBNAIL-DNA.md`, `TITLE-DNA.md`, `VIRAL-KEYWORDS.md`, `top_viral.csv`.
**30 thumbnail templates** (poster: `studio/templates/THUMB-TEMPLATES.jpg`), har thumbnail par starred slang line (1000+ line bank, `studio/tools/slang.py`).
Text size + jagah competitors ke 151 viral thumbnails se naapi hui (medium, banday ke bagal mein). Har run par text + template + kaun dikhe random —
1000 students ek hi case banayen to bhi thumbnails alag.

**DI PRO (Remotion) — sab se upar:** narration + 3D ghoomta satellite + asli 911 waveform map par + freeze frame laal circle +
evidence table (phone par footage) + time-jump + akhbar par sazaa stamp + shuru mein 10-15 s highlights. `python3 studio/tools/dipro.py <project>`
(Node.js chahiye). **Captions apni marzi ke:** 10 styles (`studio/templates/CAPTION-STYLES.jpg`) + size / rang / jagah / font. Highlights
B02 B03 B04 B07 B10 B12 mein bhi.

## Qaide
- Asli awaaz kabhi mute nahi. Music nahi.
- Sirf agency / DA / court ki original footage — competitor ki edited video kabhi nahi (copyright).
- Bachay / bystanders / number plates blur.
- Titles mein koi naam / shehar / case naam nahi.
- Keys sirf `studio/config.env` — kabhi share / upload / screenshot nahi.
- License code edit / bypass nahi hota. Naya PC → teacher se reset.
