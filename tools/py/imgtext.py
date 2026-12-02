"""Korean text rendering into texture images."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONTS = {
    'l': 'NanumSquareNeo-aLt.ttf', 'r': 'NanumSquareNeo-bRg.ttf', 'b': 'NanumSquareNeo-cBd.ttf',
    'eb': 'NanumSquareNeo-dEb.ttf', 'h': 'NanumSquareNeo-eHv.ttf',
    'g': 'tools/fonts/Galmuri11.ttf', 'gb': 'tools/fonts/Galmuri11-Bold.ttf', 'g9': 'tools/fonts/Galmuri9.ttf',
    'g7': 'tools/fonts/Galmuri7.ttf', 'gc': 'tools/fonts/Galmuri11-Condensed.ttf',
}
_fc = {}


def font(name, size):
    k = (name, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(os.path.join(ROOT, FONTS[name]), size)
    return _fc[k]


def is_pixel(name):
    return name.startswith('g')


# ---------------- analysis of original text images
def ink_mask(img, bg=None):
    a = np.asarray(img.convert('RGBA')).astype(int)
    if bg is None:
        bg = a[0, 0]
    diff = np.abs(a[..., :3] - np.array(bg[:3])).sum(-1)
    adiff = np.abs(a[..., 3] - bg[3])
    return (diff > 90) | (adiff > 90)


def lines(img, bg=None, mingap=None):
    """-> list of dict(y0,y1,x0,x1,gaps=[(x0,x1)]) for each text line."""
    m = ink_mask(img, bg)
    rows = m.any(1)
    bands = []
    y = 0
    H = m.shape[0]
    while y < H:
        if rows[y]:
            y0 = y
            while y < H and rows[y]:
                y += 1
            bands.append([y0, y])
        else:
            y += 1
    # merge tiny separations (dots of i/j etc.)
    merged = []
    for b in bands:
        if merged and b[0] - merged[-1][1] <= 1 and (b[1] - b[0] < 4 or merged[-1][1] - merged[-1][0] < 4):
            merged[-1][1] = b[1]
        else:
            merged.append(b)
    out = []
    for y0, y1 in merged:
        cols = np.where(m[y0:y1].any(0))[0]
        if len(cols) == 0:
            continue
        h = y1 - y0
        g = []
        thr = mingap or max(8, int(h * 1.2))
        for a, b in zip(cols[:-1], cols[1:]):
            if b - a > thr:
                g.append((int(a) + 1, int(b)))
        out.append(dict(y0=y0, y1=y1, x0=int(cols[0]), x1=int(cols[-1]) + 1, gaps=g))
    return out


# ---------------- drawing
def _mask_text(size_wh, items, ss):
    """items: (x, y, text, fontobj) at final scale; returns L mask at ss scale."""
    W, H = size_wh
    m = Image.new('L', (W * ss, H * ss), 0)
    d = ImageDraw.Draw(m)
    for x, y, t, f in items:
        d.text((x * ss, y * ss), t, font=f, fill=255)
    return m


def text_width(t, fname, size, track=0):
    f = font(fname, size)
    if track:
        return sum(f.getlength(c) for c in t) + track * max(0, len(t) - 1)
    return f.getlength(t)


def draw(img, box, text, fn='b', size=None, color=(255, 255, 255, 255), align='c', valign='c',
         shear=0.0, track=0, lh=1.25, stroke=0, stroke_color=(0, 0, 0, 255), grad=None,
         maxsize=None, minsize=6, bands=None, fit=True, shadow=None):
    """Draw multi-line text (\\n) into box=(x0,y0,x1,y1) of RGBA img (in place).
    bands: optional list of (y0,y1) per line (original line positions).
    A line may contain '{G}' markers; with bands given as dicts holding 'gaps', text around
    each marker is right/left aligned to the gap."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    ls = text.split('\n')
    pix = is_pixel(fn)
    ss = 1 if pix else 4
    n = len(ls)

    def layout(sz):
        f = font(fn, sz)
        asc, desc = f.getmetrics()
        bb = f.getbbox('가힣각')
        c0 = (bb[1] + bb[3]) / 2.0
        items = []
        lineh = sz * lh
        tot = lineh * (n - 1) + sz
        ok = True
        for i, t in enumerate(ls):
            if bands:
                b = bands[i]
                by0, by1 = (b['y0'], b['y1']) if isinstance(b, dict) else b
                cy = (by0 + by1) / 2.0
                ty = cy - c0
            else:
                if valign == 'c':
                    top = y0 + (bh - tot) / 2.0
                elif valign == 't':
                    top = y0
                else:
                    top = y1 - tot
                ty = top + i * lineh + sz / 2.0 - c0
            sh_extra = abs(shear) * sz
            if t.strip() and (ty + bb[1] < y0 - 0.5 or ty + bb[3] > y1 + 0.5):
                ok = False
            if '{G}' in t:
                parts = t.split('{G}')
                gaps = b['gaps']
                if len(gaps) < len(parts) - 1:
                    raise ValueError('not enough gaps for %r' % t)
                # first part right-aligned to first gap, middle parts between gaps, last left-aligned
                for k, p in enumerate(parts):
                    p = p.strip(' ') if k not in (0, len(parts) - 1) else p
                    if not p.strip():
                        continue
                    w = text_width(p, fn, sz, track)
                    if k == 0:
                        px = gaps[0][0] - 2 - w
                        if px < x0: ok = False
                    elif k == len(parts) - 1:
                        px = gaps[k - 1][1] + 2
                        if px + w > x1: ok = False
                    else:
                        px = gaps[k - 1][1] + 2
                        if px + w > gaps[k][0] - 2: ok = False
                    items.append((px, ty, p))
                continue
            w = text_width(t, fn, sz, track) + sh_extra
            if w > bw:
                ok = False
            if align == 'c':
                px = x0 + (bw - w) / 2.0
            elif align == 'l':
                px = x0
            else:
                px = x1 - w
            items.append((px + (sh_extra if shear > 0 else 0) * 0, ty, t))
        if not bands and tot > bh + 1:
            ok = False
        return ok, items, f

    if size is None:
        top = maxsize or int(min(bh, max(b['y1'] - b['y0'] for b in bands) * 1.08 if bands else bh) + 1)
        sz = top
        while sz > minsize:
            ok, items, f = layout(sz)
            if ok:
                break
            sz -= 1
        size = sz
    ok, items, f = layout(size)
    if not ok and fit:
        print('  warn: text does not fit', repr(text[:30]), size)
    W, H = img.size
    m = Image.new('L', (W * ss, H * ss), 0)
    d = ImageDraw.Draw(m)
    for px, ty, t in items:
        if track:
            cx = px
            for c in t:
                d.text((cx * ss, ty * ss), c, font=font(fn, size * ss) if ss > 1 else f, fill=255)
                cx += f.getlength(c) + track
        else:
            d.text((px * ss, ty * ss), t, font=font(fn, size * ss) if ss > 1 else f, fill=255)
    if shear:
        cy = (y0 + y1) / 2.0 * ss
        m = m.transform(m.size, Image.AFFINE, (1, shear, -shear * cy, 0, 1, 0), Image.BICUBIC)
    if ss > 1:
        m = m.resize((W, H), Image.LANCZOS)
    _composite(img, m, color, stroke, stroke_color, grad, shadow, box)
    return size


def _composite(img, m, color, stroke, stroke_color, grad, shadow, box):
    W, H = img.size
    base = img
    if shadow:
        dx, dy, sc = shadow
        sm = Image.new('L', (W, H), 0); sm.paste(m, (dx, dy))
        layer = Image.new('RGBA', (W, H), sc); layer.putalpha(sm)
        base.alpha_composite(layer)
    if stroke:
        sm = m.filter(ImageFilter.MaxFilter(stroke * 2 + 1))
        layer = Image.new('RGBA', (W, H), stroke_color)
        a = np.asarray(sm).astype(float) / 255 * (stroke_color[3] / 255.0)
        layer.putalpha(Image.fromarray((a * 255).astype('uint8')))
        base.alpha_composite(layer)
    if grad:
        top, bot = grad
        y0, y1 = box[1], box[3]
        arr = np.zeros((H, W, 4), dtype=float)
        for y in range(H):
            t = min(1, max(0, (y - y0) / max(1, (y1 - y0 - 1))))
            arr[y, :, :] = [top[k] * (1 - t) + bot[k] * t for k in range(4)]
        layer = Image.fromarray(arr.astype('uint8'), 'RGBA')
    else:
        layer = Image.new('RGBA', (W, H), color)
    a = np.asarray(m).astype(float) / 255 * (np.asarray(layer)[..., 3] / 255.0)
    layer.putalpha(Image.fromarray((a * 255).clip(0, 255).astype('uint8')))
    base.alpha_composite(layer)


# ---------------- clearing
def clear(img, rect=None, color=None, mode='fill'):
    """mode fill: solid color (default sampled at rect top-left - 1); 'h': per-row copy from left edge;
    'v': per-column copy from top edge; 'hi': per-row interpolate left/right edges."""
    W, H = img.size
    x0, y0, x1, y1 = rect or (0, 0, W, H)
    a = np.asarray(img).copy()
    if mode == 'fill':
        if color is None:
            color = tuple(a[y0, max(0, x0 - 1)]) if rect else tuple(a[0, 0])
        a[y0:y1, x0:x1] = color
    elif mode == 'h':
        src = a[y0:y1, max(0, x0 - 1)]
        a[y0:y1, x0:x1] = src[:, None, :]
    elif mode == 'hi':
        l = a[y0:y1, max(0, x0 - 1)].astype(float); r = a[y0:y1, min(W - 1, x1)].astype(float)
        for k in range(x1 - x0):
            t = (k + 0.5) / (x1 - x0)
            a[y0:y1, x0 + k] = (l * (1 - t) + r * t).astype('uint8')
    elif mode in ('hm', 'hmd'):
        # per-row most frequent (quantized) color over the row incl. margins
        for y in range(y0, y1):
            row = a[y, max(0, x0 - 12):min(W, x1 + 12)].astype(int)
            keep = (row[:, :3].min(1) < 170) if mode == 'hm' else (row[:, :3].max(1) > 120)
            if keep.sum() >= 4:
                row = row[keep]
            q = (row // 24)
            keys = q[:, 0] * 10000 + q[:, 1] * 100 + q[:, 2] + q[:, 3] * 1000000
            vals, cnt = np.unique(keys, return_counts=True)
            k = vals[cnt.argmax()]
            sel = row[keys == k]
            a[y, x0:x1] = sel.mean(0).astype('uint8')
    elif mode == 'hr':
        src = a[y0:y1, min(W - 1, x1)]
        a[y0:y1, x0:x1] = src[:, None, :]
    elif mode == 'v':
        src = a[max(0, y0 - 1), x0:x1]
        a[y0:y1, x0:x1] = src[None, :, :]
    img.paste(Image.fromarray(a, 'RGBA'))
    return img
