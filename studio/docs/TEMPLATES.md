# Templates

Har template ek folder: `studio/templates/<ID>-<naam>/template.json` (+ `preview.jpg`).
List: `python3 studio/tools/templates.py` · Previews dobara: `python3 studio/tools/templates.py --previews <project> [src_id] [second]`

| ID | Look | Kab |
|---|---|---|
| B01 | Raw footage + white captions | jail / booking, sab se safe |
| B02 | Yellow word-pop captions | Karens, sovereign citizens, tez baat-cheet |
| B03 | Bodycam camera UI (AXON-style timestamp + REC) | DUI, traffic stops, mixed |
| B04 | Case doc: map + case cards + section cards | murder — 911 → bodycam → interrogation → court |
| B05 | Evidence marks: red circle / arrow + photo cards | interrogation, cheezein dikhani hon |
| B06 | Desktop "case files" window | files / evidence dekhne wali feel |
| B07 | Case-file side panel (charge / date / agency) | audits, bad cops |
| B08 | Red glowing frame | strong branding |
| B09 | Shorts 9:16 | clips (`--preview` ke saath) |
| B10 | Dashcam chase (dashcam UI + speed feel) | chases, pursuits |
| B11 | Courtroom lower-third | sentencing / verdict |
| B12 | Investigation desk (sab kuch, red frame) | shootings, top videos |

B04 / B05 / B06 / B07 / B12 ke elements `edit.json` se aate hain (`marks`, `photos`, `map`, `case_cards` — studio/CLAUDE.md).
Har template mein `blur` (chehre / plates) aur section cards chalte hain.

## Apna template (S01, S02 …)
B01 copy karo → `studio/templates/S01-mera/template.json` edit:
```json
{"name": "Mera look", "about": "kab use karna",
 "size": [1920, 1080],
 "bg": "blur",                       "bg_color": "0B0B0D",
 "box": [x, y, w, h],                "grade": "eq=saturation=0.9",
 "chrome": "none | bodycam | dashcam | courtroom | casefile | desktop | securitycam | letterbox | frame | vertical_band",
 "features": ["marks", "photos", "map", "casecards"],
 "chrome_opts": {"accent": "E10600", "label": "...", "title": "...", "cam": "...", "watermark": "..."},
 "caption": {"mode": "chunk | pop", "font": "sans | bold | serif | mono", "size": 58, "color": "FFFFFF",
             "hl": "FFD400", "outline": 4, "box": false, "y": 0.92, "words": 6, "upper": false},
 "hook": {"font": "bold", "size": 104, "color": "FFFFFF", "accent": "E10600", "y": 0.16},
 "card": {"font": "bold", "size": 120, "accent": "E10600", "label": "CHAPTER", "min": 3.0},
 "clock": false, "clock_pos": "tl | tr", "tag": true}
```
Sirf jo badalna hai woh likho — baqi default. Check: `build.py <project> --template S01 --still 120 --src bodycam`.
