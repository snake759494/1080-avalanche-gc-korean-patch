"""Replace images inside a GC TPL; supports changing size (new data appended, header repointed)."""
import struct, tex0, tpl
BLK = tex0.BLK

def datasize(w, h, fmt):
    bw, bh, bpp = BLK[fmt]
    return ((w + bw - 1) // bw) * ((h + bh - 1) // bh) * bw * bh * bpp // 8

def replace(d, idx, img, w=None, h=None):
    d = bytearray(d)
    n, tab = struct.unpack_from('>II', d, 4)
    ih = struct.unpack_from('>I', d, tab + 8 * idx)[0]
    oh, ow, fmt, doff = struct.unpack_from('>HHII', d, ih)
    w = w or ow; h = h or oh
    if (w, h) != (ow, oh) and datasize(w, h, fmt) <= datasize(ow, oh, fmt):
        struct.pack_into('>HHII', d, ih, h, w, fmt, doff)
    elif (w, h) != (ow, oh):
        while len(d) % 32: d.append(0)
        doff = len(d)
        d += bytes(datasize(w, h, fmt))
        struct.pack_into('>HHII', d, ih, h, w, fmt, doff)
    t = {'w': w, 'h': h, 'fmt': fmt, 'data': doff}
    d = bytearray(tex0.encode_into(d, t, img))
    maxlod = d[ih + 0x22]
    if maxlod and (w, h) == (ow, oh):
        from PIL import Image
        off = doff + datasize(w, h, fmt)
        for l in range(1, maxlod + 1):
            lw, lh = max(1, w >> l), max(1, h >> l)
            im = img.convert('RGBA').resize((lw, lh), Image.LANCZOS)
            d = bytearray(tex0.encode_into(d, {'w': lw, 'h': lh, 'fmt': fmt, 'data': off}, im))
            off += datasize(lw, lh, fmt)
    return d

def get(d, idx):
    t = tpl.tpl_images(d)[idx]
    return tpl.decode(d, t)
