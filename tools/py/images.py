"""Apply image text translations (work/trans/img_*.py specs) to TPL textures."""
import os, sys, importlib.util, glob
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tpl, tplmod, imgtext as IT

ROOT = os.path.dirname(os.path.dirname(HERE))
W = os.path.join(ROOT, 'work')
TR = os.path.join(ROOT, 'trans') if os.path.isdir(os.path.join(ROOT, 'trans')) else os.path.join(W, 'trans')


def load_specs():
    specs = []
    for p in sorted(glob.glob(os.path.join(TR, 'img_*.py'))):
        spec = importlib.util.spec_from_file_location(os.path.basename(p)[:-3], p)
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        specs += m.SPECS
    return specs


def ink_color(img, bg):
    a = np.asarray(img.convert('RGBA')).astype(int)
    m = IT.ink_mask(img, bg)
    if not m.any():
        return (255, 255, 255, 255)
    px = a[m]
    lum = px[:, :3].sum(1)
    sel = px[lum >= np.percentile(lum, 80)] if (np.array(bg[:3]).sum() < 384) else px[lum <= np.percentile(lum, 20)]
    return tuple(int(v) for v in np.median(sel, 0))


def _size_for(fn, target, sample='가힣각'):
    """font size whose glyph height (of sample) ~= target px"""
    best = 6
    sample = sample.replace(chr(10), '') or '가'
    for sz in range(6, 200):
        bb = IT.font(fn, sz).getbbox(sample)
        if bb[3] - bb[1] <= target + 0.5:
            best = sz
        else:
            break
    return best


def _lines_from_mask(m, mingap=None):
    rows = m.any(1); out = []; y = 0; H = len(rows)
    while y < H:
        if rows[y]:
            y0 = y
            while y < H and rows[y]: y += 1
            if out and y0 - out[-1][1] <= 1 and (y - y0 < 4 or out[-1][1] - out[-1][0] < 4):
                out[-1][1] = y
            else:
                out.append([y0, y])
        else:
            y += 1
    res = []
    for y0, y1 in out:
        cols = np.where(m[y0:y1].any(0))[0]
        if len(cols):
            res.append(dict(y0=y0, y1=y1, x0=int(cols[0]), x1=int(cols[-1]) + 1, gaps=[]))
    return res


def snap(orig, bg, box, text, q, clears=None):
    """원본 글자의 실제 위치·크기를 측정해 박스/최대 크기/줄 위치를 맞춘다."""
    def no(why):
        if os.environ.get('SNAPDBG'):
            print('  snap skip:', why, repr(text[:12]))
        return box, q.get('maxsize'), None
    if q.get('cap'):  # 원본 글자 높이를 직접 지정한 경우: 크기 고정
        ms = _size_for(q.get('font', 'b'), q['cap'] + 2)
        q['minsize'] = ms
        return box, ms, None
    if q.get('nofit') or 'size' in q or '{G}' in text or q.get('bands') is False:
        return no('opt')
    x0, y0, x1, y1 = [int(v) for v in box]
    # 측정 영역: 박스와 가장 많이 겹치는 지우기 영역(원본 글자를 덮도록 잡은 곳)
    if clears and clears != 'all':
        best, bo = None, 0
        for c in clears:
            r = [int(v) for v in c[:4]]
            ov = max(0, min(r[2], x1) - max(r[0], x0)) * max(0, min(r[3], y1) - max(r[1], y0))
            if ov > bo: best, bo = r, ov
        if best:
            x0, y0 = min(x0, best[0]), min(y0, best[1]); x1, y1 = max(x1, best[2]), max(y1, best[3])
    crop = orig.crop((x0, y0, x1, y1))
    a = np.asarray(crop.convert('RGBA')).astype(int)
    if a.shape[0] < 4 or a.shape[1] < 4:
        return no('tiny')
    # 배경 = 가장자리 픽셀의 중앙값 (줄무늬 배경에도 견고)
    edge = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    lbg = tuple(int(v) for v in np.median(edge, 0))
    if q.get('bg'):
        lbg = tuple(q['bg'])
    if lbg[3] < 60:
        m = a[..., 3] > 90
    else:
        m = IT.ink_mask(crop, lbg)
    m = m.copy()
    rowstd = a[..., :3].std(1).max(-1)
    m[(m.mean(1) > 0.85) & (rowstd < 18)] = False  # 고른 색의 가로 띠(배경 줄무늬) 제거
    if m.mean() > 0.8 or m.mean() < 0.005:
        return no('ink %.3f' % m.mean())
    ls = [l for l in _lines_from_mask(m, q.get('mingap')) if l['y1'] - l['y0'] >= 4]
    if not ls:
        return no('nolines')
    n = len(text.split(chr(10)))
    hs = sorted(l['y1'] - l['y0'] for l in ls)
    target = q.get('cap') or hs[len(hs) // 2]
    if target < 5:
        return no('small')
    ms = _size_for(q.get('font', 'b'), target + (2 if any('가' <= c <= '힣' for c in text) else 0))
    ix0 = min(l['x0'] for l in ls) + x0; ix1 = max(l['x1'] for l in ls) + x0
    iy0 = min(l['y0'] for l in ls) + y0; iy1 = max(l['y1'] for l in ls) + y0
    al = q.get('align', 'c')
    if al == 'c':
        cx = (ix0 + ix1) / 2.0; half = min(cx - x0, x1 - cx)
        nx0, nx1 = int(round(cx - half)), int(round(cx + half))
    elif al == 'l':
        nx0, nx1 = max(x0, ix0), x1
    else:
        nx0, nx1 = x0, min(x1, ix1)
    if len(ls) == n:
        bands = [dict(l, y0=l['y0'] + y0, y1=l['y1'] + y0, gaps=[]) for l in ls]
        return (nx0, y0, nx1, y1), ms, bands
    # 줄 수가 다르면 원본 글자 덩어리의 세로 범위에 맞춰 줄을 고르게 배치
    lh = (iy1 - iy0) / float(n)
    if n > 1 and lh * 0.8 > target:
        t2 = int(min(lh / 1.3, target * 1.3))
        ms = _size_for(q.get('font', 'b'), t2 + 2)
        target = t2
        bands = [dict(y0=int(round(iy0 + k * lh + (lh - target) / 2)), y1=int(round(iy0 + k * lh + (lh + target) / 2)), gaps=[]) for k in range(n)]
        return (nx0, y0, nx1, y1), ms, bands
    if n > 1:  # 원본보다 줄이 많으면 원본 글자 영역 높이를 나눠 크기를 정한다
        ms = _size_for(q.get('font', 'b'), max(5, int(lh / 1.25)) + 2)
    cy = (iy0 + iy1) / 2.0; half = min(cy - y0, y1 - cy)
    return (nx0, int(round(cy - half)), nx1, int(round(cy + half))), ms, None


def apply_one(img, e):
    """e: dict(text=..., **opts). Returns new RGBA image."""
    orig = img.copy()
    W_, H_ = img.size
    fn = e.get('fn')
    if callable(fn):
        return fn(img) or img
    if e.get('bg'):
        bg = tuple(e['bg'])
    elif 'bgpt' in e:
        bg = tuple(orig.getpixel(e['bgpt']))
    else:
        a = np.asarray(orig)
        border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
        vals, cnt = np.unique(border.reshape(-1, 4), axis=0, return_counts=True)
        bg = tuple(int(v) for v in vals[cnt.argmax()])
    box = e.get('box', (0, 0, W_, H_))
    clears = e.get('clear', 'all')
    if clears == 'all':
        IT.clear(img, box if 'box' in e and e.get('clearbox', True) else None, bg if len(bg) == 4 else None)
    elif clears:
        for c in clears:
            rect, mode = (c[:4], c[4]) if len(c) > 4 else (c, 'fill')
            if isinstance(mode, tuple):
                IT.clear(img, rect, mode, 'fill')
            else:
                IT.clear(img, rect, None, mode)
    if 'parts' in e:
        for pt in e['parts']:
            q = dict((k, v) for k, v in e.items() if k not in ('parts', 'clear', 'keep', 'post'))
            q.update(pt)
            pbox = q.get('box', box)
            pcolor = q.get('color') or ink_color(orig.crop(pbox), bg)
            kw = {k: q[k] for k in ('size', 'align', 'valign', 'shear', 'track', 'lh', 'stroke', 'stroke_color', 'grad', 'maxsize', 'minsize', 'shadow') if k in q}
            nb, ms, bands = snap(orig, bg, pbox, q['text'], q, e.get('clear'))
            if ms: kw['maxsize'] = ms; kw['minsize'] = ms if q.get('cap') else min(kw.get('minsize', 6), ms)
            IT.draw(img, nb, q['text'], fn=q.get('font', 'b'), color=pcolor, bands=bands, **kw)
        for r in e.get('keep', []):
            img.paste(orig.crop(r), r[:2])
        for post in e.get('post', []):
            post(img, orig)
        return img
    text = e['text']
    color = e.get('color') or ink_color(orig.crop(box), bg)
    bands = None
    if e.get('bands', True) and 'size' not in e and not e.get('nobands'):
        ls = IT.lines(orig.crop(box), bg, e.get('mingap'))
        for l in ls:
            l['y0'] += box[1]; l['y1'] += box[1]
            l['gaps'] = [(a + box[0], b + box[0]) for a, b in l['gaps']]
        if len(ls) == len(text.split('\n')):
            bands = ls
            for li, gl in (e.get('gaps') or {}).items():
                bands[li]['gaps'] = list(gl)
    if '{G}' in text and not bands:
        raise ValueError('gap layout needs matching line count: %r' % text)
    kw = {k: e[k] for k in ('size', 'align', 'valign', 'shear', 'track', 'lh', 'stroke', 'stroke_color', 'grad', 'maxsize', 'minsize', 'shadow') if k in e}
    if '{G}' not in text:
        nb, ms, sb = snap(orig, bg, box, text, e, e.get('clear'))
        if ms:
            kw['maxsize'] = ms; kw['minsize'] = min(kw.get('minsize', 6), ms); box = nb; bands = sb
    IT.draw(img, box, text, fn=e.get('font', 'b'), color=color, bands=bands, **kw)
    for r in e.get('keep', []):
        img.paste(orig.crop(r), r[:2])
    for post in e.get('post', []):
        post(img, orig)
    return img


def run(getfile, putfile, only=None, preview=None):
    specs = load_specs()
    byfile = {}
    for s in specs:
        byfile.setdefault(s['f'], []).append(s)
    for f, lst in byfile.items():
        rel = 'files/1080Data/' + f
        d = bytes(getfile(rel))
        ims = tpl.tpl_images(d)
        for e in lst:
            if only and not any(o in '%s#%d' % (f, e['i']) for o in only):
                continue
            t = ims[e['i']]
            img = tpl.decode(d, t).convert('RGBA')
            try:
                new = apply_one(img.copy(), e)
            except Exception as ex:
                print('ERR', f, e['i'], ex); raise
            if preview is not None:
                preview.append((f, e['i'], img, new))
            d = bytes(tplmod.replace(d, e['i'], new))
        putfile(rel, d)


def sheet(previews, out, maxw=1400):
    rows = []
    for f, i, a, b in previews:
        s = 2 if max(a.size) < 300 else 1
        a2 = a.resize((a.width * s, a.height * s), Image.NEAREST); b2 = b.resize((b.width * s, b.height * s), Image.NEAREST)
        rows.append((f, i, a2, b2))
    Wd = min(maxw, max(r[2].width * 2 + 30 for r in rows))
    H = sum(r[2].height + 18 for r in rows)
    c = Image.new('RGBA', (max(Wd, 400), H), (90, 30, 90, 255))
    from PIL import ImageDraw
    d = ImageDraw.Draw(c); y = 0
    for f, i, a2, b2 in rows:
        d.text((2, y), '%s #%d' % (f, i), fill=(255, 255, 0, 255)); y += 12
        c.alpha_composite(a2, (0, y)); c.alpha_composite(b2, (a2.width + 20, y)); y += a2.height + 6
    c.convert('RGB').save(out)


if __name__ == '__main__':
    # preview: python images.py out.png [filter...]
    import build
    pv = []
    run(build.getfile, build.putfile, only=sys.argv[2:] or None, preview=pv)
    # split into pages
    page, ph, k = [], 0, 0
    for p in pv:
        h = p[2].height * (2 if max(p[2].size) < 300 else 1) + 18
        if ph + h > 1400 and page:
            sheet(page, sys.argv[1].replace('.png', '_%d.png' % k)); k += 1; page, ph = [], 0
        page.append(p); ph += h
    if page:
        sheet(page, sys.argv[1].replace('.png', '_%d.png' % k))
    print('pages', k + 1)
