"""Build patched GameCube ISO: python isobuild.py original.iso out.iso patchdir
patchdir mirrors the disc root: files/... (FST files) and sys/main.dol (same size)."""
import os, sys, struct, shutil


def build(src, dst, pdir):
    shutil.copyfile(src, dst)
    f = open(dst, 'r+b')
    h = f.read(0x440)
    dol_off = struct.unpack_from('>I', h, 0x420)[0]
    fst_off, fst_sz = struct.unpack_from('>II', h, 0x424)
    f.seek(fst_off); fst = bytearray(f.read(fst_sz))
    n = struct.unpack_from('>I', fst, 8)[0]
    st = n * 12
    name = lambda i: fst[st + (struct.unpack_from('>I', fst, i * 12)[0] & 0xffffff):].split(b'\0')[0].decode()
    paths = {}
    stack = [(n, '')]
    i = 1
    ends = [0]
    while i < n:
        while stack and i >= stack[-1][0]: stack.pop()
        base = stack[-1][1] if stack else ''
        if fst[i * 12]:
            nxt = struct.unpack_from('>I', fst, i * 12 + 8)[0]
            stack.append((nxt, base + name(i) + '/'))
        else:
            paths[(base + name(i)).lower()] = i
            o, s = struct.unpack_from('>II', fst, i * 12 + 4)
            ends.append(o + s)
        i += 1
    cur = (max(ends) + 0x7fff) & ~0x7fff
    disc_max = 1459978240
    for root, _, fs in os.walk(os.path.join(pdir, 'files')):
        for fn in fs:
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, os.path.join(pdir, 'files')).replace(os.sep, '/').lower()
            idx = paths[rel]
            data = open(full, 'rb').read()
            o, s = struct.unpack_from('>II', fst, idx * 12 + 4)
            if len(data) > s:
                o = cur; cur = (cur + len(data) + 0x7fff) & ~0x7fff
                if cur > disc_max: raise SystemExit('disc full')
            f.seek(o); f.write(data)
            struct.pack_into('>II', fst, idx * 12 + 4, o, len(data))
    dolp = os.path.join(pdir, 'sys', 'main.dol')
    if os.path.exists(dolp):
        data = open(dolp, 'rb').read()
        f.seek(dol_off); f.write(data)
    f.seek(fst_off); f.write(fst)
    f.close()


if __name__ == '__main__':
    build(*sys.argv[1:4])
