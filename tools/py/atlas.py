"""Build 8x32 Korean font atlas (I8) from an original 8x8 ASCII atlas image.
cells 0..63: original ASCII (scaled), cells 96..223: Korean glyphs for bytes 0x80..0xFF.
Row 0 of every cell = width marker (255 from left..right), glyph drawn below."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CELL = 32


def load_charmap():
    p = os.path.join(ROOT, 'work', 'charset.txt')
    chars = open(p, encoding='utf-8').read().strip() if os.path.exists(p) else ''
    return {c: 0x80 + i for i, c in enumerate(chars)}


def encode(s, cmap):
    out = bytearray()
    for c in s:
        if c in cmap: out.append(cmap[c])
        elif ord(c) < 0x80: out.append(ord(c))
        else: raise KeyError('char %r not in charset' % c)
    return bytes(out)


def make(src_img, chars, font_path, shear=0.18, size=None, cell=CELL, rows=32):
    src = np.asarray(src_img.convert('L'))
    sc = src.shape[1] // 8
    atlas = Image.new('L', (cell * 8, cell * rows), 0)
    assert 96 + len(chars) <= 8 * rows
    # ASCII part: rescale glyphs, then redraw a crisp marker line
    for i in range(64):
        r, c = divmod(i, 8)
        g = src[r * sc:(r + 1) * sc, c * sc:(c + 1) * sc]
        mk = np.where(g[0] >= 250)[0]
        body = Image.fromarray(g.copy()); body.paste(0, (0, 0, sc, 1))
        body = body.resize((cell, cell), Image.LANCZOS)
        atlas.paste(body, (c * cell, r * cell))
        if len(mk):
            x0 = int(round(mk.min() * cell / sc)); x1 = int(round(mk.max() * cell / sc))
            atlas.paste(255, (c * cell + x0, r * cell, c * cell + x1 + 1, r * cell + 1))
    # Korean part
    size = size or int(cell * 0.72)
    font = ImageFont.truetype(font_path, size)
    for k, ch in enumerate(chars):
        i = 96 + k
        r, c = divmod(i, 8)
        if ch == ' ':  # 좁은 공백: 빈 칸 + 짧은 폭 마커
            atlas.paste(255, (c * cell + 1, r * cell, c * cell + 1 + max(4, cell // 2), r * cell + 1))
            continue
        big = Image.new('L', (cell * 4, cell * 4), 0)
        d = ImageDraw.Draw(big)
        d.text((cell, cell), ch, font=font, fill=255)
        big = big.transform(big.size, Image.AFFINE, (1, shear, -shear * cell * 2, 0, 1, 0), Image.BICUBIC)
        a = np.asarray(big)
        ys, xs = np.where(a > 40)
        x0, x1 = xs.min(), xs.max()
        top = cell + int(size * 0.12)  # roughly align to latin cap top
        glyph = big.crop((x0, top - int(cell * 0.18), x1 + 1, top - int(cell * 0.18) + cell - 1))
        gx = c * cell + 1
        atlas.paste(glyph, (gx, r * cell + 1))
        w = min(cell - 1, glyph.width + max(1, cell // 9))
        atlas.paste(255, (gx, r * cell, gx + w, r * cell + 1))
    return atlas
