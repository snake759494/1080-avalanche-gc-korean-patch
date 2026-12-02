# -*- coding: utf-8 -*-
# 매치 로딩 화면: 코스 정보 상자(358x124)와 지도 라벨(358x168) - 숫자는 원본 픽셀을 옮기고 라벨/단위만 한글
import os, glob
import numpy as np
import tpl, imgtext as T

_h = os.path.dirname(os.path.abspath(__file__))
ROOT = next(d for d in (os.path.dirname(_h), os.path.dirname(os.path.dirname(_h))) if os.path.isdir(os.path.join(d, 'work', 'orig')))
W = (255, 255, 255, 255)
LABELS = ['해발 고도', '표고차', '면적', '적설량']
UNITS = ['m', 'm', '에이커', 'm']


def words(mask, y0, y1, gap=6):
    cols = np.where(mask[y0:y1].any(0))[0]
    out = []
    if len(cols) == 0:
        return out
    s = cols[0]; p = cols[0]
    for c in cols[1:]:
        if c - p > gap:
            out.append((int(s), int(p) + 1)); s = c
        p = c
    out.append((int(s), int(p) + 1))
    return out


def bands(mask):
    rows = mask.any(1); out = []; y = 0
    while y < len(rows):
        if rows[y]:
            y0 = y
            while y < len(rows) and rows[y]: y += 1
            if y - y0 >= 5: out.append((y0, y))
        else:
            y += 1
    return out


def stats(img):
    orig = img.copy()
    a = np.asarray(orig).astype(int)
    mask = a[..., :3].min(-1) > 190
    bs = bands(mask)
    if len(bs) != 4:
        print('  stats: unexpected rows', bs); return img
    for k, (y0, y1) in enumerate(bs):
        ws = words(mask, y0, y1)
        left = [w for w in ws if w[0] < 170]; right = [w for w in ws if w[0] >= 170]
        h = y1 - y0
        if left:
            T.clear(img, (left[0][0] - 2, y0 - 2, left[-1][1] + 2, y1 + 2), None, 'hm')
            T.draw(img, (left[0][0], y0 - 3, 200, y1 + 3), LABELS[k], fn='b', color=W, align='l', size=15)
        if len(right) >= 2:
            num = right[0]; xe = right[-1][1]
            crop = orig.crop((num[0] - 1, y0 - 2, num[1] + 1, y1 + 2))
            T.clear(img, (num[0] - 2, y0 - 2, xe + 2, y1 + 2), None, 'hm')
            f = T.font('b', 15)
            uw = f.getlength(UNITS[k])
            T.draw(img, (int(xe - uw - 2), y0 - 3, xe + 2, y1 + 3), UNITS[k], fn='b', color=W, align='r', size=15)
            nx = int(xe - uw - 6 - crop.width)
            img.paste(crop, (nx, y0 - 2))
    return img


def maplabel(img):
    orig = img.copy()
    a = np.asarray(orig).astype(int)
    Hh = a.shape[0]
    mask = a[..., :3].min(-1) > 170
    mask[:Hh - 19] = False
    mask[:, :180] = False
    mask[:, a.shape[1] - 4:] = False
    mask[Hh - 2:] = False
    bs = bands(mask)
    if not bs:
        return img
    y0, y1 = bs[-1]
    ws = [w for w in words(mask, y0, y1, 5) if w[0] > 179]
    if len(ws) < 2:
        return img
    match = ws[0]
    if match[1] - match[0] < 40:
        print('  map: unexpected label', ws); return img
    T.clear(img, (match[0] - 2, y0 - 1, match[1] + 2, y1 + 1), None, 'hm')
    T.draw(img, (match[0] - 10, y0 - 3, match[1] + 1, y1 + 3), '매치', fn='b', color=W, align='r', maxsize=int((y1 - y0) * 1.25))
    return img


SPECS = []
for p in sorted(glob.glob(os.path.join(ROOT, 'work', 'orig', 'P-GTEE', 'files', '1080Data', 'loadScr', 'matchload', '*.tpl'))):
    d = open(p, 'rb').read()
    rel = 'loadScr/matchload/' + os.path.basename(p)
    for i, t in enumerate(tpl.tpl_images(d)):
        if (t['w'], t['h']) == (358, 124):
            SPECS.append(dict(f=rel, i=i, fn=stats))
        elif (t['w'], t['h']) == (358, 168):
            SPECS.append(dict(f=rel, i=i, fn=maplabel))
