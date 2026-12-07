"""Optional story layers — SIRF un templates mein jinke template.json "features" mein hon (B04, B05, B06, B07, B12):
  marks      red circle / red arrow at a moment   edit.json "marks":  [{"at": src_sec, "dur": 3, "type": "circle"|"arrow",
                                                                       "x": 0-1, "y": 0-1, "r": 0.08, "text": "HIS HANDS"}]
             (x, y = jagah source frame ke hisaab se: 0,0 upar-baen, 1,1 neeche-daen)
  photos     postcard photo card slides in        "photos": [{"at": src_sec, "dur": 5, "frame": src_sec | "file": "photos/x.jpg",
                                                              "caption": "THE SUSPECT", "side": "right"|"left"}]
  map        map intro with red pin (after hook)   "map": {"place": "Dallas, Texas"} ya {"lat": .., "lon": .., "label": "DALLAS, TX"}
  casecards  "CASE DETAILS" card at a moment       "case_cards": [{"at": src_sec, "title": "CASE DETAILS", "lines": ["...", "..."]}]
Qaida: sirf stills (photos, map, case ki apni sources ke frames). Competitor / news package footage kabhi nahi.
"""
import io, json, math, os, subprocess, urllib.parse, urllib.request
from PIL import Image, ImageDraw, ImageFilter

pil_font = wrap = None                      # build.py injects these (same fonts everywhere)
UA = {'User-Agent': 'bodycam-studio/1 (+https://github.com)'}


def feats(T):
    return set(T.get('features') or [])


# ---------------------------------------------------------------- red circle / arrow (ASS vector drawing)
def _circle(r):
    k = 0.5523 * r; c = r
    return (f'm {c} 0 b {c + k} 0 {2 * c} {c - k} {2 * c} {c} b {2 * c} {c + k} {c + k} {2 * c} {c} {2 * c} '
            f'b {c - k} {2 * c} 0 {c + k} 0 {c} b 0 {c - k} {c - k} 0 {c} 0')


def _arrow(L):
    return f'm 0 22 l {L - 56} 22 l {L - 56} 0 l {L} 30 l {L - 56} 60 l {L - 56} 38 l 0 38'


def mark_events(T, E, s, e, disp, ev, esc, ass_col):
    """disp = (ox, oy, dw, dh): source video ka output frame mein rect."""
    if 'marks' not in feats(T):
        return ''
    ox, oy, dw, dh = disp; red = ass_col(T.get('mark_color', 'FF1E1E')); out = ''
    for m in E.get('marks') or []:
        a = m['at'] - s; b = a + m.get('dur', 3)
        if b <= 0 or a >= e - s:
            continue
        a = max(0, a); b = min(e - s, b)
        x = ox + m.get('x', 0.5) * dw; y = oy + m.get('y', 0.5) * dh
        pop = '\\fscx0\\fscy0\\t(0,180,\\fscx112\\fscy112)\\t(180,280,\\fscx100\\fscy100)'
        if m.get('type', 'circle') == 'circle':
            r = int(m.get('r', 0.08) * dw)
            out += ev(a, b, 'Hook', '{\\an5\\pos(%d,%d)\\1a&HFF&\\3c%s\\bord9\\shad0\\blur0.6%s\\p1}%s{\\p0}' % (x, y, red, pop, _circle(r)), 3)
            ty = y + r + 50
        else:
            L = int(m.get('len', 0.22) * dw); ang = m.get('angle', 35)      # arrow comes from upper-left by default
            tx = x - L * math.cos(math.radians(ang)); tyy = y - L * math.sin(math.radians(ang))
            out += ev(a, b, 'Hook', '{\\an4\\pos(%d,%d)\\frz%d\\1c%s\\bord3\\3c&H000000&\\shad0\\fad(120,0)\\p1}%s{\\p0}' % (tx, tyy, -ang, red, _arrow(L)), 3)
            ty = tyy - 40
        if m.get('text'):
            out += ev(a, b, 'Hook', '{\\an5\\pos(%d,%d)\\fs54\\1c&HFFFFFF&\\3c%s\\bord0\\shad0\\4c%s\\xbord14\\ybord8\\fad(150,0)}%s'
                      % (x, min(ty, T['size'][1] - 80), red, red, esc(m['text'].upper())), 4)
    return out


# ---------------------------------------------------------------- photo postcard
def postcard_png(img, caption, path, tilt=-4, width=560):
    im = img.convert('RGB'); im.thumbnail((width, int(width * 0.8)))
    pad, cap_h = 18, 78 if caption else 18
    card = Image.new('RGBA', (im.width + 2 * pad, im.height + pad + cap_h), (245, 242, 235, 255))
    card.paste(im, (pad, pad))
    if caption:
        d = ImageDraw.Draw(card); f = pil_font('bold', 46)
        d.text(((card.width - d.textlength(caption.upper(), font=f)) / 2, im.height + pad + 12), caption.upper(), font=f, fill=(25, 25, 25))
    sh = Image.new('RGBA', (card.width + 60, card.height + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([30, 36, card.width + 30, card.height + 36], fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(card, (30, 30))
    sh.rotate(tilt, expand=True, resample=Image.BICUBIC).save(path)


def photo_overlays(T, E, src, s, e, crop, workdir, proj):
    """-> [(png, start, end, x, y)] in piece time."""
    if 'photos' not in feats(T):
        return []
    W, H = T['size']; bx, by, bw, bh = T['box']; out = []
    for i, p in enumerate(E.get('photos') or []):
        a = p['at'] - s; b = a + p.get('dur', 5)
        if b <= 0 or a >= e - s:
            continue
        png = os.path.join(workdir, f'photo_{i}_{abs(hash(json.dumps(p, sort_keys=True))) % 10**8}.png')
        if not os.path.exists(png):
            if p.get('file'):
                img = Image.open(os.path.join(proj, p['file']))
            else:
                fr = png + '.jpg'
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{p.get("frame", p["at"]):.2f}', '-i', src,
                                *(['-vf', f'crop={crop}'] if crop else []), '-frames:v', '1', fr], capture_output=True)
                img = Image.open(fr); img.load(); os.remove(fr)
            postcard_png(img, p.get('caption', ''), png, tilt=-4 if p.get('side', 'right') == 'right' else 4,
                         width=int(min(W, H) * (0.5 if W > H else 0.75)))
        pw, ph = Image.open(png).size
        x = bx + bw - pw - 30 if p.get('side', 'right') == 'right' else bx + 30
        y = by + (bh - ph) / 2 - 20
        out.append((png, max(0, a), min(e - s, b), int(x), int(y)))
    return out


# ---------------------------------------------------------------- map card
def _tile_xy(lat, lon, z):
    n = 2 ** z; x = (lon + 180) / 360 * n
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    return x, y


def geocode(place):
    q = urllib.parse.urlencode({'q': place, 'format': 'json', 'limit': 1})
    r = json.load(urllib.request.urlopen(urllib.request.Request(f'https://nominatim.openstreetmap.org/search?{q}', headers=UA), timeout=20))
    return (float(r[0]['lat']), float(r[0]['lon'])) if r else None


def map_png(T, M, path, zoom=12):
    """dark satellite (Esri) map, red pin in the centre, label. Free tiles, attribution printed."""
    W, H = T['size']
    lat, lon = M.get('lat'), M.get('lon')
    if lat is None:
        g = geocode(M['place'])
        if not g:
            raise RuntimeError(f'map: jagah nahi mili: {M["place"]}')
        lat, lon = g
    z = M.get('zoom', zoom); ts = 256
    cx, cy = _tile_xy(lat, lon, z); px, py = cx * ts, cy * ts
    x0, y0 = int((px - W / 2) // ts), int((py - H / 2) // ts); x1, y1 = int((px + W / 2) // ts), int((py + H / 2) // ts)
    big = Image.new('RGB', ((x1 - x0 + 1) * ts, (y1 - y0 + 1) * ts), (20, 22, 26))
    lab = Image.new('RGBA', big.size, (0, 0, 0, 0))
    E = 'https://server.arcgisonline.com/ArcGIS/rest/services/{}/MapServer/tile/{}/{}/{}'
    def tile(svc, tx, ty):
        try:
            return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(E.format(svc, z, ty, tx), headers=UA), timeout=20).read()))
        except Exception:
            return None
    for tx in range(x0, x1 + 1):
        for ty in range(y0, y1 + 1):
            t = tile('World_Imagery', tx, ty)
            if t:
                big.paste(t.convert('RGB'), ((tx - x0) * ts, (ty - y0) * ts))
            t = tile('Canvas/World_Dark_Gray_Reference', tx, ty)
            if t:
                lab.alpha_composite(t.convert('RGBA'), ((tx - x0) * ts, (ty - y0) * ts))
    from PIL import ImageEnhance
    if M.get('natural'):                       # di.py aerial: asli rang, koi label / vignette nahi
        ox, oy = int(px - x0 * ts - W / 2), int(py - y0 * ts - H / 2)
        big.crop((ox, oy, ox + W, oy + H)).save(path); return
    big = ImageEnhance.Brightness(ImageEnhance.Color(big).enhance(0.55)).enhance(0.5).convert('RGBA')
    big.alpha_composite(lab); big = big.convert('RGB')
    ox, oy = int(px - x0 * ts - W / 2), int(py - y0 * ts - H / 2)
    im = big.crop((ox, oy, ox + W, oy + H))
    d = ImageDraw.Draw(im, 'RGBA')
    v = Image.new('L', (W, H), 0); ImageDraw.Draw(v).ellipse([-W * 0.2, -H * 0.3, W * 1.2, H * 1.3], fill=255)
    im = Image.composite(im, Image.new('RGB', (W, H), (0, 0, 0)), v.filter(ImageFilter.GaussianBlur(160)))
    d = ImageDraw.Draw(im, 'RGBA')
    lab = (M.get('label') or M.get('place', '')).upper()
    f = pil_font('bold', 72 if W > H else 64); tw = d.textlength(lab, font=f)
    d.rectangle([W / 2 - tw / 2 - 24, H / 2 + 70, W / 2 + tw / 2 + 24, H / 2 + 162], fill=(225, 20, 20, 235))
    d.text((W / 2 - tw / 2, H / 2 + 74), lab, font=f, fill='white')
    d.text((20, H - 34), 'Imagery © Esri, Maxar, Earthstar Geographics', font=pil_font('sans', 20), fill=(160, 160, 160))
    im.save(path)


def map_pin_ass(T, header, ev):
    """pulsing red pin rings at the centre."""
    W, H = T['size']; cx, cy = W // 2, H // 2; red = '&H1E1EFF&'; out = header
    out += ev(0, 30, 'Hook', '{\\an5\\pos(%d,%d)\\1c%s\\bord0\\shad0\\p1}%s{\\p0}' % (cx, cy, red, _circle(16)), 5)
    for k in range(10):
        out += ev(k * 0.8, k * 0.8 + 1.6, 'Hook', '{\\an5\\pos(%d,%d)\\1a&HFF&\\3c%s\\bord5\\shad0\\fscx20\\fscy20'
                  '\\t(0,1600,\\fscx160\\fscy160\\3a&HFF&)\\p1}%s{\\p0}' % (cx, cy, red, _circle(60)), 4)
    return out


# ---------------------------------------------------------------- case-details card
def casecard_png(T, base_png, title, lines, path):
    W, H = T['size']; im = Image.open(base_png).convert('RGB')
    d = ImageDraw.Draw(im, 'RGBA'); acc = tuple(int(T['card']['accent'][i:i + 2], 16) for i in (0, 2, 4))
    pw, ph = int(W * (0.62 if W > H else 0.86)), int(H * (0.62 if W > H else 0.5)); x0, y0 = (W - pw) // 2, (H - ph) // 2
    d.rectangle([x0, y0, x0 + pw, y0 + ph], fill=(14, 14, 18, 235), outline=(255, 255, 255, 50), width=2)
    d.rectangle([x0, y0, x0 + pw, y0 + 86], fill=acc + (255,))
    d.text((x0 + 30, y0 + 14), (title or 'CASE DETAILS').upper(), font=pil_font('bold', 58), fill='white')
    f = pil_font('sans', 44 if W > H else 40); y = y0 + 120
    for ln in lines[:6]:
        for i, part in enumerate(wrap(d, ln, f, pw - 110)[:2]):
            if i == 0:
                d.ellipse([x0 + 34, y + 18, x0 + 50, y + 34], fill=acc + (255,))
            d.text((x0 + 70, y), part, font=f, fill='white'); y += 56
        y += 14
    im.save(path)
