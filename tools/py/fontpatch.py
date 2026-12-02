"""main.dol patch: extend the 8x8 (64 glyph) atlas font engine to 8 x R square-cell atlases
(R = texH*8/texW; R=32 -> 256 cells). Bytes 0x80-0xFF map to glyph cells 96..223 (Korean).
Font struct grows 0xC8 -> 0x310: left[256]@4, right[256]@0x104, width[256]@0x204,
0x304 unused flags, 0x308 row shift (texcoord units, frac 5), 0x30C row step (=32/R).
Texcoords switch from u8 frac3 (1/8) to u8 frac5 (1/32): col -> col*4, row -> row<<shift."""
import struct
from ppc import *
from dol import Dol

P = []  # (addr, expected disasm, new word)


def p(a, exp, w): P.append((a, exp, w))


# ---- glyph index lookup 0x8001d1f0
p(0x8001d1f0, 'lwz r0, 0xc4(r3)', lwz(0, 0x30c, 3))
p(0x8001d1f4, 'clrlwi. r0, r0, 0x1f', cmpwi(0, 16))
p(0x8001d1f8, 'beq 0x8001d27c', bne(0x8001d1f8, 0x8001d27c))
G = 0x8001d27c
gl = [clrlwi(4, 4, 24), cmplwi(4, 0x61), blt(G + 8, G + 0x18), cmplwi(4, 0x7a), bgt(G + 0x10, G + 0x18),
      addi(4, 4, -0x20), addi(3, 4, -0x20), cmplwi(3, 0xdf), BLELR, li(3, -1), BLR]
for k, w in enumerate(gl):
    p(G + 4 * k, None, w)

# ---- font init 0x8001d2b8
p(0x8001d2f8, 'stw r0, 0xc4(r18)', stw(0, 0x304, 18))
I = 0x8001d300
init = [rlwinm(0, 22, 3, 0, 28),      # r0 = H*8
        divw(16, 0, 23),              # R = H*8 / W
        li(0, 32), divw(0, 0, 16),    # step = 32/R
        stw(0, 0x30c, 18),
        cntlzw(0, 0), subfic(0, 0, 31),
        stw(0, 0x308, 18),
        NOP]
for k, w in enumerate(init):
    p(I + 4 * k, None, w)
p(0x8001d3c8, 'stb r0, 0x44(r28)', 0)  # filled below (stb)
p(0x8001d3d4, 'stb r0, 0x84(r28)', 0)


def stb(s, off, a): return (38 << 26) | (s << 21) | (a << 16) | (off & 0xffff)


P[-2] = (0x8001d3c8, 'stb r0, 0x44(r28)', stb(0, 0x104, 28))
P[-1] = (0x8001d3d4, 'stb r0, 0x84(r28)', stb(0, 0x204, 28))
p(0x8001ea48, 'li r3, 0xc8', li(3, 0x310))

# ---- string width measure 0x8001d44c
p(0x8001d4cc, 'extsb r4, r3', clrlwi(4, 3, 24))
p(0x8001d4f0, 'lbz r0, 0x44(r3)', lbz(0, 0x104, 3))

# ---- 0x8001d5a0 (word wrap / width)
for a, r in ((0x8001d60c, 5), (0x8001d67c, 4), (0x8001d6ec, 4)):
    p(a, 'extsb r%d, r3' % r, clrlwi(r, 3, 24))
p(0x8001d624, 'addi r3, r3, 0x84', addi(3, 3, 0x204))
p(0x8001d69c, 'addi r0, r3, 0x84', addi(0, 3, 0x204))
p(0x8001d70c, 'addi r0, r3, 0x84', addi(0, 3, 0x204))

# ---- draw 1 0x8001d7e0
p(0x8001d844, 'beq 0x8001d854', b(0x8001d844, 0x8001d854))
p(0x8001d854, 'srawi r17, r3, 3', mr(17, 20))
p(0x8001d858, 'addze r17, r17', NOP)
p(0x8001d8cc, 'li r7, 3', li(7, 5))
p(0x8001d9a0, 'lwz r0, 0xc4(r24)', lwz(0, 0x304, 24))
p(0x8001db1c, 'beq 0x8001db24', lwz(17, 0x30c, 24))
p(0x8001db20, 'slwi r17, r17, 2', NOP)
p(0x8001db80, 'extsb r3, r3', clrlwi(3, 3, 24))
p(0x8001db84, 'lwz r5, 0xc4(r24)', lwz(5, 0x308, 24))
p(0x8001db88, 'srawi r0, r3, 3', None)
p(0x8001db8c, 'slwi r4, r0, 3', add(4, 24, 3))
p(0x8001db90, 'clrlwi r3, r3, 0x1d', rlwinm(3, 3, 2, 27, 29))
p(0x8001db94, 'add r4, r4, r3', NOP)
p(0x8001db98, 'add r4, r24, r4', NOP)
p(0x8001dbdc, 'clrlwi. r5, r5, 0x1f', NOP)
p(0x8001dbe0, 'clrlwi r5, r0, 0x18', slw(5, 0, 5))
p(0x8001dc60, 'beq 0x8001dc68', NOP)
p(0x8001dc64, 'slwi r5, r5, 2', NOP)
p(0x8001dd5c, 'addi r3, r3, 1', addi(3, 3, 4))
p(0x8001ddb0, 'lbz r3, 0x44(r4)', lbz(3, 0x104, 4))

# ---- draw 2 0x8001de88
p(0x8001df50, 'lwz r0, 0xc4(r29)', lwz(0, 0x304, 29))
p(0x8001df64, 'beq 0x8001df74', b(0x8001df64, 0x8001df74))
p(0x8001df74, 'srawi r19, r3, 3', mr(19, 17))
p(0x8001df78, 'addze r19, r19', NOP)
p(0x8001e01c, 'li r7, 3', li(7, 5))
p(0x8001e06c, 'lwz r4, 0xc4(r29)', lwz(4, 0x304, 29))
p(0x8001e134, 'beq 0x8001e13c', lwz(20, 0x30c, 29))
p(0x8001e138, 'slwi r20, r20, 2', NOP)
p(0x8001e200, 'extsb r0, r3', clrlwi(0, 3, 24))
p(0x8001e204, 'lwz r7, 0xc4(r29)', lwz(7, 0x308, 29))
p(0x8001e208, 'srawi r3, r0, 3', None)
p(0x8001e20c, 'slwi r4, r3, 3', rlwinm(28, 0, 2, 27, 29))
p(0x8001e210, 'clrlwi r28, r0, 0x1d', add(20, 29, 0))
p(0x8001e214, 'add r20, r4, r28', NOP)
p(0x8001e218, 'add r20, r29, r20', NOP)
p(0x8001e2e0, 'beq 0x8001e2e8', NOP)
p(0x8001e2e4, 'slwi r27, r27, 2', slw(27, 27, 7))
p(0x8001e414, 'addi r7, r7, 1', addi(7, 7, 4))
p(0x8001e460, 'lbz r3, 0x44(r20)', lbz(3, 0x104, 20))
p(0x8001e514, 'extsb r3, r3', clrlwi(3, 3, 24))
p(0x8001e534, 'addi r0, r3, 0x84', addi(0, 3, 0x204))
p(0x8001e584, 'extsb r3, r3', clrlwi(3, 3, 24))
p(0x8001e5a4, 'addi r0, r3, 0x84', addi(0, 3, 0x204))


def apply(D):
    for a, exp, w in P:
        o = D.a2o(a)
        if exp is not None:
            cur = D.dis(a, 1)[0]
            got = (cur.mnemonic + ' ' + cur.op_str).strip()
            if got != exp:
                raise SystemExit('mismatch at %x: %r != %r' % (a, got, exp))
        if w is not None:
            struct.pack_into('>I', D.d, o, w)


if __name__ == '__main__':
    import sys
    D = Dol(sys.argv[1])
    apply(D)
    for a, exp, w in P:
        if w is not None:
            i = D.dis(a, 1)[0]
            print(hex(a), (exp or '-').ljust(26), '=>', i.mnemonic, i.op_str)
    if len(sys.argv) > 2:
        open(sys.argv[2], 'wb').write(D.d)
