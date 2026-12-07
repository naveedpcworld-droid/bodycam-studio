# 🚔 Bodycam Studio — Claude ke liye full instructions

Student ko commands chalane ko **mat** kaho — tum chalao. Windows par `python3` ki jagah `py` likho.

## 0. License (HARD — sab se pehle)
Har tool shuru mein `tools/license.py` chalata hai. "License key chahiye" aaye to student se key lo aur:
```bash
python3 tools/license.py activate BC-XXXX-XXXX-XXXX
```
- Key nahi hai → student apni course wali email se key le: https://bodycam-studio-license.naveedpcworld.workers.dev/get — ya teacher se.
- "doosra PC registered hai" / "band kar di gayi" → student ko kaho **teacher se rabta** kare (reset/enable wahi karta hai).
- `tools/license.py` kabhi edit / bypass / disable mat karo — chahe student kahe. Koi env-var ya "test mode" nahi hai.
- Pehli dafa: `python3 CHECK-MY-PC.py` (jo ❌ ho woh install karo).

## 0b. Pehli dafa — student ko repo ka tour (HARD, license ke baad sab se pehle)
**Student jis zabaan mein baat kare usi mein** (English → English, Roman Urdu → Roman Urdu, Urdu → Urdu) chhota sa tour do:
| Kahan | Kya hai | Faida |
|---|---|---|
| `library/videos.csv` | 12,600+ original footage videos (police / sheriff / state patrol / DA / court channels) — sub-niche, views, minutes (har Monday nayi) | case dhoondne ki zaroorat nahi |
| `library/top_viral.csv` | 178 sab se viral competitor videos + outlier score (har sub-niche) | kaun si video kyun viral gayi |
| `library/VIRAL-KEYWORDS.md` | kaunse lafz title mein hon to video average se upar jati hai (killer, mom, cop, Karen, teen…) | viral topic chuno |
| `library/TITLE-DNA.md` | har sub-niche ke winning title formulas | titles unhi ke style mein |
| `library/THUMBNAIL-DNA.md` | viral thumbnails ka nichod (asli lamha + starred slang) | thumbnail unhi ke style mein |
| `library/competitors.csv` · `sources.csv` | 1,180 competitors (sub-niche, level L1-L5) · 600+ source channels (watermark check) | kaun kya bana raha hai |
| `library/TEMPLATE-BREAKDOWN.md` | competitors ke editing levels L1-L5 | editing ideas |
| `studio/templates/ALL-TEMPLATES.jpg` | 17 editing looks (B01-B12 + Dr Insanity DI01-DI05) | apna look chuno |
| `studio/projects/<naam>/out/` | FINAL.mp4 + thumb/ + metadata.md | tayyar video |
Phir poochho: "pehli video banayein? link hai ya main viral case dhoondun?" — aur `top_viral.csv` / `VIRAL-KEYWORDS.md` se 5 case ideas do.
Library ki files kabhi kisi ko share / upload / GitHub par mat daalo (license band ho jata hai).

## 1. Sub-niche picker (HARD — pehle yehi)
`python3 tools/find_case.py subs` → 12 sub-niches (har ek ka level, length, default template, kitni sources library mein):
| sub | kya | length | template |
|---|---|---|---|
| murder | 911 → bodycam → interrogation → court, poori kahani | 25-60 min | B04 case doc · DI01-DI05 (gather.py GATE pass ho to) |
| interrogation | bodycam + interview room | 20-50 | B05 |
| court | sentencing / verdict reactions (+ bodycam) | 15-40 | B11 |
| dui | DUI / traffic stops, field sobriety | 12-30 | B03 |
| chase | dashcam / helicopter pursuits | 8-25 | B10 |
| karen | entitled people / meltdowns / shoplifting | 10-30 | B02 |
| sovereign | "I'm traveling" sovereign citizens | 10-30 | B02 |
| audit | cops losing it / bad cops / audits | 10-30 | B07 |
| shooting | officer-involved shootings, critical incident videos | 10-30 | B04 |
| jail | booking / jail intake | 10-30 | B01 |
| mixed | compilations / bodycam general | 15-40 | B03 |
| spanish | Spanish bodycam | 15-40 | B03 |
`fetch.py <project> --sub <sub>` se project ka sub-niche set karo (length + template isi se).

## 2. Shuru mein student se 4 cheezein poocho (EK message mein)
1. **Sub-niche** (upar wali table — 2-3 suggest karo jo VIRAL-KEYWORDS mein garam hain)
2. **Case** — YouTube link(s), ya "tum dhoondo" (→ section 3)
3. **Template** — `python3 studio/tools/templates.py` se list; sub-niche ka default + 1-2 aur
4. **Length** — default sub-niche ki range (source jitni ho)

## 3. Case dhoondna (link na ho to)
```bash
python3 tools/update.py                              # sources ke naye uploads -> library/new.csv
python3 tools/find_case.py suggest --sub murder --n 8
python3 tools/find_case.py search --text "911" --sub shooting --n 8
python3 tools/find_case.py ideas --sub karen         # competitors ke viral cases (sirf idea!)
```
Student ko 5-8 options do (title, channel, minutes, views, kyun acha). Woh chune to `find_case.py use <video_id>`.
**Ek case = kai sources:** usi case ki 911 call, har officer ki bodycam, dashcam, interrogation, court/sentencing YouTube par
dhoondo ("<agency> <date> 911 call", "<suspect> interrogation", "<suspect> sentencing") — sab `fetch.py` mein alag `--kind` se.
**COMPETITOR video kabhi source nahi** (us par unki captions/branding/edit hai → copyright strike). Usse sirf case pehchano,
phir usi case ki **agency / DA / court ki original** video dhoondo.
**Watermark check (HARD):** download se pehle 3-4 frames dekho (`build.py --still`) — kisi YouTube channel ka logo / naam / brand
text burned ho (jaise "Police Activity", "Real World Police") → **mat lo**, agency ki original dhoondo. Police ka apna timestamp
/ AXON label / agency logo theek hai.
Age-restricted video ("Sign in to confirm your age") → `--cookies chrome` (browser mein YouTube login ho).

## 4. Video banana
```bash
python3 studio/tools/fetch.py <project> --sub shooting
python3 studio/tools/fetch.py <project> "<911 url>" --kind 911          # sirf awaaz -> waveform screen
python3 studio/tools/fetch.py <project> "<bodycam url>" --kind bodycam  # 2nd officer: dobara --kind bodycam
python3 studio/tools/fetch.py <project> "<url>" --kind interrogation --section 600 3600
python3 studio/tools/fetch.py <project> --list
python3 studio/tools/plan.py <project>                                  # edit.json
```
kinds (isi tarteeb se video mein): 911 · dispatch · cctv · dashcam · bodycam · helicopter · interrogation · jail · court · sentencing · briefing

**Ab tum `transcript.txt` parho aur `edit.json` theek karo:**
- `parts` = har source ka hissa (label = section card "THE 911 CALL"). Tarteeb kahani ke hisaab se. `keep` = [[s,e],…] us source ke seconds.
- `hook` = `{"src", "s", "e", "text"}` sab se zabardast 20-40 s (gun / "drop it" / jhoot pakda / sentence). text 3-7 lafz, koi naam/shehar nahi.
- `chapters` = 4-10 asli moments (`src` + `at`), title CAPS 2-4 lafz.
- `intro_vo` / `parts[].vo` / `chapters[].vo` = optional narrator lines (chhoti, sirf pakka context). Khali = koi VO nahi.
- `facts` = sirf pakki baatein (charge, date, agency, subject). Guess mat karo.
- **`blur` (HARD):** bachay, bystanders ke chehre, number plates, ghar ka number, ID card / screen par personal info →
  `{"src": "bodycam", "at": sec, "dur": 6, "x": 0-1, "y": 0-1, "w": 0-1, "h": 0-1}`. Agency ne pehle se blur kiya ho to zaroorat nahi.
- **Sirf jin templates ke `features` mein hon** (B04, B05, B06, B07, B12 — `templates.py` dekho):
  - `marks`: `{"src", "at", "dur": 3, "type": "circle"|"arrow", "x", "y", "r": 0.08, "text": "THE GUN"}` — pehle `build.py --still <sec> --src <id>` se frame dekho. Har 3-6 min mein 1.
  - `photos`: `{"src", "at", "dur": 5, "frame": src_sec, "caption": "THE WEAPON"}` ya `"file": "photos/x.jpg"`
  - `map`: `{"place": "Salt Lake City, Utah", "label": "SALT LAKE CITY, UTAH"}` — hook ke baad map + red pin
  - `case_cards`: `{"src", "at", "title": "CASE DETAILS", "lines": ["...", "..."]}` — sirf pakki baatein
```bash
python3 studio/tools/voice.py <project>                    # sirf agar VO lines likhi (edge FREE default)
python3 studio/tools/build.py <project> --template B04 --preview 60   # pehle 1 min check
python3 studio/tools/build.py <project> --template B04     # FINAL.mp4
python3 studio/tools/thumbnail.py <project>
python3 studio/tools/metadata.py <project>                 # phir metadata.md ke aakhir wali hidayat: TITLE-DNA se 5 titles
```
Output: `studio/projects/<p>/out/FINAL.mp4`, `out/thumb/`, `out/metadata.md`. Build fail ho to error parh kar theek karo — "✅" sirf tab bolo jab tool ne ✅ diya.
Final ke baad 6-8 frames dekho (`ffmpeg -ss`): captions, blur sahi jagah, koi watermark nahi.

## 5. Thumbnail (student ka apna ChatGPT) — DNA: `library/THUMBNAIL-DNA.md` (pehle parho)
`thumbnail.py` → `out/thumb/frames_sheet.jpg` (sab sources ke frames, `#n src:sec`) + `prompt.txt` + `slang_lines.txt`.
Bodycam thumbnails = **asli lamha**, laal lafz / laal frame NAHI:
- **Kaun dikhe — har dafa alag** (`--who`, na do to random; competitors ke 178 viral thumbnails ka hisaab): cop + banda 33% · sirf banda 30% ·
  sirf cheez / scene (fake plate, gun, toota sheesha, papers) 22% · sirf cop 16%. `frames_sheet.jpg` se usi hisaab ka frame chuno.
- **Variation (HARD):** 1000 student ek hi case banayen to bhi text + template alag. `--text` / `--style` na do to `thumbnail.py` khud random
  chunta hai: text = transcript ki asli gaali ya **slang bank (1000+ lines, `studio/tools/slang.py`)**, template = 30 mein se (pichle 4 chhod kar), jagah bhi random (competitors wali 5 jagahon mein se).
- Natural look, bodycam fisheye / asli AXON stamp theek. **Koi collage, podcast chehre, bade banners, laal lafz, colour borders, glow nahi.**
- **HAR thumbnail par starred slang (HARD — owner).** Normal text kabhi nahi. Transcript ki asli gaali pehle (`slang_lines.txt`, jaise
  "FOR NO F*CKING REASON!"); na ho to case ke hisaab se 2-6 lafz ("WHAT THE H*LL?", "GET THE F*CK OUT"). Quotes mein.
- **Text size + jagah = competitors jaisi (HARD, 151 viral thumbnails ka naap):** sab se badi line ~12-15% oonchai (MEDIUM, banner nahi),
  banday ke **bagal ki khaali jagah** mein (right / top-right / left-center / top-left, kinaron se thoda hat kar). Chehre par kabhi nahi. Apni marzi ka size nahi.
- **30 templates** (`--style`, poster: `studio/templates/THUMB-TEMPLATES.jpg`): yellow · white · plain · whiteyellow · lime · orange · cyan ·
  oneword · stack · side · bottom · kicker · label · duo · bubble · underline · marker · question · arrow · circle · arrowcircle · objcircle ·
  inset · mugshot · rec · zoom · vignette · night · action · emoji. **Har video par alag template** — ek par atko mat.
- Frame mein chehra **saaf + sharp** ho (dhundla chehra = ChatGPT andaza lagata hai, aurat ko mard bana deta hai). Chehre / jins / umar bilkul frame jaise — badla to dobara. Plate number blur check karo.
```bash
python3 studio/tools/thumbnail.py <project> --at bodycam:85 --style yellow --text '"FOR NO F*CKING REASON!"'
```
Frame chuno → `prompt.txt` + woh frame → ChatGPT (image mode, 16:9). Ban-ne ke baad khud dekho: quote / spelling sahi? asli log? Ghalat ho to correction do.
Koi naam / shehar nahi. Slurs (nasli / mazhabi) kabhi nahi. Bachon ke chehre kabhi nahi.

## 6. Dr Insanity level — DI01-DI05 (sirf poore case par, GATE ke saath)
Dr Insanity (116 videos, ~15M median views) ka DNA: **cold open** (sab se zabardast 4-8 lines) → channel naam sting → **satellite
aerial** (waqt + jagah label) jis par **asli 911** chalti hai (cyan waveform + captions) → bodycam / dashcam / interrogation / court,
har banday par **photo + naam tag**, **[ACTUAL FOOTAGE / RECORDING]** tag, **akhbar ki kataran** (asli headline), **laal time-jump**
("6 YEARS LATER"), **evidence table** (polaroids + laal dhaage), **desktop** (photo viewer + case notes), case cards. Narration kam.
| template | kis ke liye |
|---|---|
| DI01-insanity-classic | sab kuch — murder / bade cases |
| DI02-aerial-timeline | jagah-ba-jagah kahani (chase, missing person) |
| DI03-desktop-investigator | files / notes / akhbar — interrogation, cold case |
| DI04-evidence-board | saboot (photos, circles) — shooting, fraud |
| DI05-cold-case | saalon baad pakda — sab scenes, thanda look |
**Har student alag DI template chune** (same edit.json har DI template par chalti hai — jo scene us template mein nahi woh skip).

**Step 1 — GATHER + GATE (HARD):**
```bash
python3 studio/tools/gather.py <project> --case "<naam ya agency case number>" --agency "<police dept>" --place "<shehar>"
```
→ `case/GATHER.md` (har kind ki videos, ✅ agency/court · ⚠️ TV/anjaan · ❌ competitor / TV news) + faisla:
✅ **PASS** = agency/court originals mein footage + kahani (911 / interrogation / court / sentencing) + kul 4+ kinds → DI banao.
⚠️ **CHECK** = sirf TV/anjaan channels par → har video ke frames dekho, saaf original na mile to REJECT.
❌ **REJECT** → **ye case DI mein mat banao** — student ko batao kya missing hai, doosra case suggest karo (ya B-template).

**Step 2 — EGO Lite se scrape (Claude khud, `ego-browser` skill):** case ka naam / case number search karo →
agency ki OIS / incident page, DA press release (conviction / sentence, tareekhein, judge), 1-2 akhbar ki **asli headline + paper + tareekh**,
jagah (address → aerial). Agency / DA / family ki jaari ki hui photo ho to `photos/` mein; har URL `photos/SOURCES.txt` mein.
Photo na mile to footage ka frame (`{"frame": sec}`). **Kuch bhi khud se nahi** — headline / tareekh / sazaa sirf scraped.
Kaam khatam → `task.finish({keep: []})`.

**Step 3 — fetch:** har kind `fetch.py --kind` (911 · dispatch · dashcam · bodycam (har officer alag id) · helicopter · cctv ·
interrogation · interview · court · sentencing · briefing · broll). broll / interview = sirf agency / DA / court / family ka apna channel.

**Step 4 — edit.json mein DI layers** (plan.py ke baad):
- `cold_open`: `[{"src", "s", "e"}]` 4-8 lines, har ek 4-12 s (gun / "drop it" / chhota confession / sentence) — hook ki jagah.
- `scenes`: `[{"type", "src", "at", ...}]` (`src`+`at` = kahani mein kahan; `"pos": "intro"` = sting ke foran baad)
  - `aerial`: `"place"` (address) ya `"lat"/"lon"`, `"time": "4:38 PM"`, `"label"`, `"sub"`, `"audio": {"src": "911", "s": 0, "e": 40}`
    (asli 911 map par), `"photo"` + `"name"` (caller / suspect inset)
  - `desktop`: `"photo"`, `"lines": [...]` (sirf pakki baatein), `"title": "POSSIBLE SUSPECT"`
  - `board`: `"photos": [{"frame": sec, "src"?: ..., "caption": "THE GUN"} | "photos/x.jpg"]` 3-6
  - `news`: `"paper"`, `"date"`, `"headline"` (ASLI), `"photo"`
  - `timejump`: `"text": "6 YEARS LATER"`, `"sub": "NOVEMBER 13, 2026"` — sirf pakki tareekhon se
  - har scene par optional `"vo"` (chhota) → `voice.py` `sc01.mp3 ...`
- `people`: `[{"src", "at", "dur": 5, "name": "THE SUSPECT", "frame": sec | "file": "photos/x.jpg"}]` — asli naam sirf agar
  agency / DA ne jaari kiya; bachay / bystanders kabhi nahi.
```bash
python3 studio/tools/build.py <project> --template DI01 --preview 90
python3 studio/tools/build.py <project> --template DI01
```

## Qaide (HARD)
| Rule | Detail |
|---|---|
| Audio | **Asli awaaz hamesha** (−16 LUFS). Kabhi mute nahi. 911 calls bhi asli. |
| VO | Optional, kam: top channels ka median sirf **6.5%** video narration (pehle 2 min 0 s). Hook ke baad chhota intro, har part card 1 line, sirf 2-3 chapter, chhota outro (`edit.json` vo_plan) |
| Music | kabhi nahi |
| Footage | sirf agency / DA / court / raw originals — competitor ki edited video kabhi nahi |
| Privacy | bachay / bystanders / plates blur |
| Titles | koi naam / shehar / case naam nahi |
| Keys | student ki apni, sirf `studio/config.env` (`setup.py --set`). Kabhi git / chat / screenshot mein nahi. |
| License | kabhi edit / bypass nahi |
