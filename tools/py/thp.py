"""THP (GameCube video) reader/writer."""
import struct, io
def read(p):
    d=open(p,'rb').read()
    (magic,ver,maxbuf,maxaud,fps,nframes,firstsz,datasz,compoff,offtab,firstoff,lastoff)=struct.unpack_from('>4sIIIfIIIIIII',d,0)
    ncomp=struct.unpack_from('>I',d,compoff)[0]; types=d[compoff+4:compoff+4+ncomp]
    hasaudio = 1 in types
    frames=[]; off=firstoff; sz=firstsz
    for i in range(nframes):
        nxt,prev,isz=struct.unpack_from('>III',d,off)
        hdr=12+ (4 if hasaudio else 0)
        asz=struct.unpack_from('>I',d,off+12)[0] if hasaudio else 0
        img=d[off+hdr:off+hdr+isz]; aud=d[off+hdr+isz:off+hdr+isz+asz]
        frames.append((img,aud,sz)); off+=sz; sz=nxt
    return dict(raw=d,fps=fps,frames=frames,hasaudio=hasaudio,compoff=compoff,firstoff=firstoff)
def jpeg(img):
    # THP jpeg: entropy data lacks FF00 stuffing -> restore
    i=img.find(b'\xff\xda'); L=struct.unpack('>H',img[i+2:i+4])[0]; s=i+2+L
    e=img.rfind(b'\xff\xd9')
    body=img[s:e].replace(b'\xff',b'\xff\x00')
    return img[:s]+body+b'\xff\xd9'


def encode(im, maxlen):
    """PIL image -> THP jpeg bytes (no FF00 stuffing, no APP), <= maxlen"""
    import io as _io
    for q in list(range(92, 20, -4)) + [18, 14, 10, 7, 5]:
        b = _io.BytesIO(); im.convert('RGB').save(b, 'JPEG', quality=q, subsampling=2, optimize=False)
        j = b.getvalue()
        segs = {}; i = 2; order = []
        while True:
            m = j[i + 1]; L = struct.unpack('>H', j[i + 2:i + 4])[0]
            if m == 0xDA:
                sos = j[i:i + 2 + L]; body = j[i + 2 + L:j.rfind(b'\xff\xd9')]; break
            segs.setdefault(m, b''); segs[m] += j[i:i + 2 + L]; i += 2 + L
        body = body.replace(b'\xff\x00', b'\xff')
        out = b'\xff\xd8' + segs.get(0xDB, b'') + segs.get(0xC4, b'') + segs.get(0xC0, b'') + sos + body + b'\xff\xd9'
        if len(out) <= maxlen:
            return out, q
    raise ValueError('cannot fit')


def patch_frames(src, dst, fn):
    """fn(index, PIL image) -> new image or None"""
    t = read(src); d = bytearray(t['raw'])
    off = t['firstoff']; ha = t['hasaudio']; n = 0
    for i, (img, aud, sz) in enumerate(t['frames']):
        isz = struct.unpack_from('>I', d, off + 8)[0]
        hdr = 16 if ha else 12
        from PIL import Image
        new = fn(i, Image.open(io.BytesIO(jpeg(bytes(d[off + hdr:off + hdr + isz])))))
        if new is not None:
            try:
                jb, q = encode(new, isz)
            except ValueError:
                print('  frame', i, 'too small, kept'); off += sz; continue
            d[off + hdr:off + hdr + isz] = jb + bytes(isz - len(jb)); n += 1
        off += sz
    open(dst, 'wb').write(d)
    return n
