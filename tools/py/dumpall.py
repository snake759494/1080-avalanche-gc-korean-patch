import sys,os,struct,collections
sys.path.insert(0,os.path.dirname(__file__))
import tpl,tex0
from PIL import Image
src,dst=sys.argv[1],sys.argv[2]
fmts=collections.Counter()
for root,_,fs in os.walk(src):
    for f in fs:
        if not f.lower().endswith('.tpl'): continue
        p=os.path.join(root,f); d=open(p,'rb').read()
        if d[:4]!=b'\x00\x20\xaf\x30': print('badmagic',p); continue
        rel=os.path.relpath(p,src).replace(os.sep,'_')[:-4]
        for i,t in enumerate(tpl.tpl_images(d)):
            fmts[t['fmt']]+=1
            try:
                img=tpl.decode(d,t)
                img.save(os.path.join(dst,f'{rel}_{i:03d}_{t["w"]}x{t["h"]}_f{t["fmt"]}.png'))
            except Exception as e: print('fail',rel,i,t['fmt'],e)
print(fmts)
