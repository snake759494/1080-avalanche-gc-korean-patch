import struct,capstone
class Dol:
    def __init__(s,path):
        s.d=bytearray(open(path,'rb').read()); d=s.d
        s.secs=[]
        for i in range(18):
            off=struct.unpack_from('>I',d,i*4)[0]; addr=struct.unpack_from('>I',d,0x48+i*4)[0]; size=struct.unpack_from('>I',d,0x90+i*4)[0]
            if size: s.secs.append((off,addr,size,i<7))
        s.md=capstone.Cs(capstone.CS_ARCH_PPC,capstone.CS_MODE_32|capstone.CS_MODE_BIG_ENDIAN); s.md.skipdata=True
    def a2o(s,a):
        for off,addr,size,t in s.secs:
            if addr<=a<addr+size: return off+a-addr
    def o2a(s,o):
        for off,addr,size,t in s.secs:
            if off<=o<off+size: return addr+o-off
    def text(s):
        for off,addr,size,t in s.secs:
            if t: yield off,addr,size
    def dis(s,a,n=40):
        o=s.a2o(a)
        return list(s.md.disasm(bytes(s.d[o:o+n*4]),a))
    def u32(s,a): return struct.unpack_from('>I',s.d,s.a2o(a))[0]
