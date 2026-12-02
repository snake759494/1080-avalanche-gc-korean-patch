"""Tiny PowerPC encoder for the instructions used in patches."""
NOP = 0x60000000
BLR = 0x4e800020


def _d(op, d, a, imm): return (op << 26) | (d << 21) | (a << 16) | (imm & 0xffff)
def addi(d, a, v): return _d(14, d, a, v)
def li(d, v): return _d(14, d, 0, v)
def lwz(d, off, a): return _d(32, d, a, off)
def stw(s, off, a): return _d(36, s, a, off)
def lbz(d, off, a): return _d(34, d, a, off)
def cmplwi(a, v): return _d(10, 0, a, v)
def cmpwi(a, v): return _d(11, 0, a, v)
def subfic(d, a, v): return _d(8, d, a, v)
def rlwinm(a, s, sh, mb, me, rc=0): return (21 << 26) | (s << 21) | (a << 16) | (sh << 11) | (mb << 6) | (me << 1) | rc
def clrlwi(a, s, n): return rlwinm(a, s, 0, n, 31)
def _x(s, a, b, xo, rc=0): return (31 << 26) | (s << 21) | (a << 16) | (b << 11) | (xo << 1) | rc
def add(d, a, b): return _x(d, a, b, 266)
def divw(d, a, b): return _x(d, a, b, 491)
def slw(a, s, b): return _x(s, a, b, 24)
def cntlzw(a, s): return _x(s, a, 0, 26)
def mr(a, s): return _x(s, a, s, 444)
def b(src, dst): return (18 << 26) | ((dst - src) & 0x3fffffc)
def bc(src, dst, bo, bi): return (16 << 26) | (bo << 21) | (bi << 16) | ((dst - src) & 0xfffc)
def beq(src, dst): return bc(src, dst, 12, 2)
def bne(src, dst): return bc(src, dst, 4, 2)
def blt(src, dst): return bc(src, dst, 12, 0)
def bgt(src, dst): return bc(src, dst, 12, 1)
BLELR = 0x4c810020  # bclr 4,gt
BGELR = 0x4c800020  # bclr 4,lt
