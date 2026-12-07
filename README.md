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

Voice-over by default **FREE** (edge) aur optional. Apni ai33 / ElevenLabs key ho to Claude ko do —
woh `studio/config.env` mein save hoti hai (sirf tumhare PC par).

## Video banana
Claude se kaho: **"bodycam video banao"**. Woh poochega: sub-niche, case (link ya khud dhoonde), template, length.
Baqi sab Claude chalata hai: `fetch (har source) → plan → (voice) → build → thumbnail → metadata`.

Output: `studio/projects/<naam>/out/FINAL.mp4` + `out/thumb/` + `out/metadata.md`

## Templates
`studio/templates/ALL-TEMPLATES.jpg` — 12 looks (B01-B12): raw white, yellow pop, bodycam camera UI, case doc (map +
case cards), evidence marks, desktop files, case-file panel, red frame, Shorts 9:16, dashcam chase, courtroom, investigation desk.
Apna template banana: `studio/docs/TEMPLATES.md`.

## Thumbnail
Viral DNA license wali library mein aata hai: `library/THUMBNAIL-DNA.md`, `TITLE-DNA.md`, `VIRAL-KEYWORDS.md`, `top_viral.csv`.
6 thumbnail styles (`--style bodycam|arrow|mugshot|split|label|circle`), har thumbnail par starred slang line.

## Qaide
- Asli awaaz kabhi mute nahi. Music nahi.
- Sirf agency / DA / court ki original footage — competitor ki edited video kabhi nahi (copyright).
- Bachay / bystanders / number plates blur.
- Titles mein koi naam / shehar / case naam nahi.
- Keys sirf `studio/config.env` — kabhi share / upload / screenshot nahi.
- License code edit / bypass nahi hota. Naya PC → teacher se reset.
