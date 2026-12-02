"""Text records inside .geo files: marker 08 08 xx xx; name @+0x1c (16), text @+0x2c (48)."""
import re

_PR = re.compile(rb'^[\x20-\x7e\xff]*$')


def records(d):
    out = []
    seen = set()
    for m in re.finditer(rb'\x08\x08[\x00\xff].', d, re.S):
        i = m.start()
        if i + 0x5c > len(d) or i in seen:
            continue
        nameb = bytes(d[i + 0x1c:i + 0x2c]).split(b'\0')[0]
        textb = bytes(d[i + 0x2c:i + 0x5c]).split(b'\0')[0]
        if not nameb or not _PR.match(nameb) or not _PR.match(textb):
            continue
        if not re.search(rb'[A-Za-z]', nameb.strip(b'\xff')):
            continue
        seen.add(i)
        out.append((i + 0x2c, nameb.decode('latin1'), textb))
    return out


def set_text(d, off, b):
    assert len(b) < 48, b
    d[off:off + 48] = b + bytes(48 - len(b))
