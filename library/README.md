# library/
Ye folder **license ke saath** teacher ke server se bharta hai — git mein nahi hota.

```bash
python3 tools/license.py library     # download / update (har Monday nayi files)
python3 tools/update.py              # sources ke naye uploads -> new.csv
```
| File | Kya hai |
|---|---|
| `videos.csv` | original footage (police / sheriff / state patrol / raw / court channels) — sub-niche, views, minutes |
| `competitor_videos.csv` | competitors ki viral videos — sirf CASE pehchanne ke liye, footage kabhi nahi |
| `sources.csv` | verified source channels (watermark check ke saath) |
| `competitors.csv` | competitors: sub-niche, level L1-L5, median views |
| `top_viral.csv` · `VIRAL-KEYWORDS.md` · `TITLE-DNA.md` · `THUMBNAIL-DNA.md` · `TEMPLATE-BREAKDOWN.md` | viral DNA |
| `new.csv`, `seen.json`, `used.json` | tumhare PC ka apna (naye uploads / dekhe / use kiye) |
