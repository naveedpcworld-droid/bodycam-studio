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
- Pehli dafa: `python3 CHECK-MY-PC.py`. Koi ❌ ho to **tum khud** `python3 CHECK-MY-PC.py --fix` chalao (ffmpeg, git, **Node.js**, python packages —
  Mac: Homebrew, Windows: winget). Student ko install karne ko mat kaho. Homebrew hi na ho / password maange tabhi student se ek kaam karwao.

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
| `studio/templates/ALL-TEMPLATES.jpg` | 17 editing looks (B01-B12 + Dr Insanity DI01-DI05) + **DI PRO** (sab se upar, section 7) | apna look chuno |
| `studio/templates/CAPTION-STYLES.jpg` | 10 caption styles (DI PRO + highlights) | captions apni marzi ke |
| `studio/projects/<naam>/out/` | FINAL.mp4 + thumb/ + metadata.md | tayyar video |
Phir poochho: "pehli video banayein? link hai ya main viral case dhoondun?" — aur `top_viral.csv` / `VIRAL-KEYWORDS.md` se 5 case ideas do.
Library ki files kabhi kisi ko share / upload / GitHub par mat daalo (license band ho jata hai).

## 1. Sub-niche picker (HARD — pehle yehi)
`python3 tools/find_case.py subs` → 12 sub-niches (har ek ka level, length, default template, kitni sources library mein):
| sub | kya | length | template |
|---|---|---|---|
| murder | 911 → bodycam → interrogation → court, poori kahani | 25-60 min | B04 case doc · DI01-DI05 · **DI PRO** (gather.py GATE pass ho to) |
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

**Range = target, rukawat nahi (HARD):** table ki length competitors ka aam size hai. Case us se chhota ho to: (a) usi case ke
aur sources jodo (bodycam + dashcam + interrogation + court), ya (b) library se range wala doosra case lo (`suggest --sub X`).
Loop / repeat / padding kabhi nahi. Aur **student ko kabhi sirf "nahi ban sakta" mat kaho** — har dafa library se 5 tayyar cases do
jo chal jayenge. Student kahe "chhota hi theek hai" to source jitni video bana do.

## 3. Case dhoondna (link na ho to)
**Pehle LIBRARY, phir YouTube (HARD):** `library/videos.csv` ki `source_type`: **agency** (police / sheriff / DA ki apni) ✅ ·
**raw** (bina-edit copies, watermark check karke) ✅ · **media** (TV / news — A&E, Real World Police…) ❌ sirf case IDEA, footage nahi.
`suggest` media khud hata deta hai (`--media` = sirf ideas ke liye) — inhe dobara "official hai ya nahi" check karne ki zaroorat nahi.
Range wale istemal ke qabil cases: interrogation 20+ min ~265 · court 15+ ~50 · jail 10+ ~11 · murder 25+ ~10 (murder / jail kam hain →
ek case ke kai sources jod kar lambai banao, ya chhoti video).
`library/` khali ho to pehle `python3 tools/license.py library`. Khud YouTube search sirf tab jab library mein us sub-niche ka case na ho.
`suggest --sub X` ab **CASES** deta hai, videos nahi: ek case = usi channel ki woh sab videos jin mein wohi naam / case number ho
(911 + bodycam + interview + court). "kul min" = sab jod kar — range isi se poori hoti hai (har video `fetch.py` mein alag `--kind` se).
Range wale cases kam hon to neeche **(chhota)** cases bhi aate hain — student ko hamesha 5 options milte hain, kabhi khaali haath nahi.
- **Lambi video (range se zyada, jaise 65 min interrogation) bilkul theek** — `keep` / `--section` se best hissa lo.
- **"kul min"** = case ki sab videos; khud dekho kaunsi sach mein usi case ki hain, wohi jodo (label ghalat ho sakta hai, jaise 911 call "jail" mein).
- **raw** source plan mein chal jata hai — watermark check download ke BAAD (`build.py --still`); fail ho to agla option. Is wajah se pehle se mana mat karo.
- Library titles mein naam hote hain — "koi naam / shehar nahi" sirf TUMHARI video ke title par lagta hai.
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

## 5b. Aam ghalat-fehmiyan (HARD — inki wajah se case reject mat karo)
- **Murder = poori 911 → court chain sirf DI / DI PRO templates ke liye** (gather.py GATE). B04 case doc 2+ sources se ban jata hai
  (jaise bodycam + interrogation). GATE fail = DI nahi, B04 / B05 chalao.
- **Silent footage (jail booking, CCTV) theek hai.** "Asli awaaz kabhi mute nahi" ka matlab: jo awaaz hai use band mat karo.
  Jahan source mein awaaz hi nahi, wahan narrator VO + captions lagao (competitors yehi karte hain). Sirf music mana hai.
- **Reupload:** competitor ki edited video (captions / commentary / logo) kabhi nahi. Lekin kisi channel par agency ki **raw,
  bina-edit** copy (koi logo / naam burned nahi — watermark check pass) chal jati hai jab original YouTube par na mile.
- Interrogation sub-niche = bodycam + interview room ek case mein; library mein 20+ min wale sainkadon hain — pehle wahan dekho.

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

## 7. DI PRO — sab se upar ka level (Remotion) ⭐ owner ki pasand
DI01-DI05 (ffmpeg) se ek qadam upar: **commentary (narration) + 3D jhuka hua satellite jo ghoomta hai + asli 911 ka waveform map
ke andar (dispatcher cyan / caller safed) + kinetic lafz + freeze frame par laal circle + evidence table (polaroids + phone par footage)
+ laal time-jump + akhbar par sazaa ka stamp**, aur shuru mein **10-15 s highlights** (tez cuts, white flash, bade lafz, keyword laal).
Node.js chahiye — na ho to `dipro.py` / `CHECK-MY-PC.py --fix` **khud install** karte hain; npm packages bhi khud.
Sirf poore case par jo **gather.py GATE PASS** kare (section 6 Step 1-3 pehle). Facts / headline / tareekh sirf scraped.
```bash
python3 studio/tools/dipro.py <project> --draft          # edit.json se "story" ka draft
python3 studio/tools/dipro.py <project> --still 30       # frame check
python3 studio/tools/dipro.py <project> --preview 60     # pehle 60s
python3 studio/tools/dipro.py <project>                  # -> out/DIPRO.mp4
```
**`story` (edit.json) = video ki tarteeb, beat ba beat.** Draft ke baad `transcript.txt` parh kar Claude khud likhe:
| type | fields | kya hai |
|---|---|---|
| `highlight` | `src, s, e, text, hot:[..]` | 3-5 lamhe, har ek 2-4 s, kul 10-15 s. text = asli bola gaya jumla CAPS; `hot` = laal lafz |
| `sting` | `text` (default CHANNEL_NAME) | channel naam glitch |
| `aerial` | `lat/lon` ya `place`, `zoom` (14 shehar / 17 jagah), `time`, `label`, `vo`, `bolo:{title, lines}`, `card:{src, frame, title, sub}` | 3D satellite + type hota label |
| `call` | `src` (911 source), `s, e`, `lat/lon`, `zoom: 17`, `title`, `caller`, `dispatcher: [[s,e]]` (source seconds; na do to auto) | asli 911 map par + waveform |
| `footage` | `src, s, e`, `name` (optional naam tag), `tag` | asli footage + word captions |
| `freeze` | `src, frame, x, y, r, label, vo` | B&W freeze + laal circle ("THE SUSPECT") — x/y pehle `--still` / `build.py --still` se dekho |
| `evidence` | `photos:[{src, frame, caption} \| {file, caption}]` (3-6), `phone:{src, s, e}`, `vo` | table par polaroids + phone |
| `desktop` | `photo, title, lines:[..], file_name, vo` | case notes (sirf pakki baatein) |
| `timejump` | `text: "6 YEARS LATER"`, `sub: "OCTOBER 13, 2026"` | laal time jump |
| `news` | `paper, date, headline` (ASLI), `photo`, `stamp: "74 YEARS TO LIFE"`, `vo` | akhbar + sazaa stamp |
**Commentary (`vo`)**: ~20-25% video. Har line 1-3 chhote jumle, story aage badhaye ("What happened next took less than a minute."),
sirf pakki baatein. Asli awaaz (footage / 911) ke upar kabhi nahi — vo sirf aerial / freeze / evidence / desktop / news par.
`caption_fix: {"Buco": "Foods Co"}` = whisper ki ghalti theek (captions mein).

**Captions — student ki marzi (HARD: student se poocho kaunsa style):** poster `studio/templates/CAPTION-STYLES.jpg`
```bash
python3 studio/tools/dipro.py --captions                       # 10 styles: box yellow bold red green minimal typewriter yellowbox upper serif
python3 studio/tools/dipro.py <project> --captions yellow      # edit.json "captions" mein save
```
Aur bariki: `"captions": {"style": "yellow", "size": 60, "y": 0.8, "font": "anton", "upper": true, "words": 4, "color": "#FFFFFF",
"active": "#FFD400", "bg": "rgba(0,0,0,0.7)", "stroke": 4, "pop": true}` — jo student kahe woh badlo, phir `--still` se dikhao.
Har student alag style + alag highlights → 1000 student ek case banayen to bhi video alag.

**Highlights B templates mein bhi:** B02 B03 B04 B07 B10 B12 (`features: highlights`) — `build.py` khud shuru mein 10-15 s highlights
lagata hai, `edit.json` ke `"highlights": [{"src", "s", "e", "text", "hot"}]` se (na ho to `cold_open` ke pehle 4). `--no-hook` = band.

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
