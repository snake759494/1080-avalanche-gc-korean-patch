import re,struct,collections,sys
from dol import Dol
D=Dol('../../work/orig/P-GTEE/sys/main.dol')
R13,R2=0x802e7420,0x802e9f80
code=collections.defaultdict(list); data=collections.defaultdict(list)
for off,addr,size in D.secs if False else []: pass
for off,addr,size,t in D.secs:
    words=struct.unpack_from('>%dI'%(size//4),D.d,off)
    if t:
        hi={}
        for k,w in enumerate(words):
            a=addr+4*k; op=w>>26; rd=(w>>21)&31; ra=(w>>16)&31; imm=w&0xffff; simm=imm-0x10000 if imm&0x8000 else imm
            if op==15 and ra==0: hi[rd]=(imm<<16,k); continue
            if op in (14,32,34,40,36,38,44,48,52) and ra in hi and k-hi[ra][1]<80:
                code[(hi[ra][0]+simm)&0xffffffff].append(a)
            elif op==24 and rd in hi and k-hi[rd][1]<80:
                code[(hi[rd][0]|imm)&0xffffffff].append(a)
            if op in (14,32,34,40,36,38,44,48,52) and ra==13: code[(R13+simm)&0xffffffff].append(a)
            if op in (14,32,34,40,36,38,44,48,52) and ra==2: code[(R2+simm)&0xffffffff].append(a)
    else:
        for k,w in enumerate(words):
            if 0x80000000<=w<0x81800000: data[w].append(addr+4*k)
def strings(lo,hi,n=3):
    o=D.a2o(lo); e=D.a2o(hi)
    for m in re.finditer(rb'[\x20-\x7e]{%d,}'%n, bytes(D.d[o:e])):
        yield D.o2a(o+m.start()), m.group().decode()
