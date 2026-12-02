import sys,glob
from PIL import Image, ImageDraw
out=sys.argv[1]; pre=sys.argv[2]; ids=sys.argv[3].split(','); s=int(sys.argv[4]) if len(sys.argv)>4 else 2
ims=[]
for i in ids:
    f=glob.glob(f'../../work/dump/{pre}_{int(i):03d}_*')[0]
    im=Image.open(f).convert('RGBA'); im=im.resize((im.width*s,im.height*s),Image.NEAREST)
    bg=Image.new('RGBA',im.size,(255,0,255,255)); bg.alpha_composite(im); ims.append((i,bg))
W=max(1200,max(i.width for _,i in ims)); x=y=rh=0; pos=[]
for i,im in ims:
    if x+im.width>W: x=0;y+=rh+14;rh=0
    pos.append((x,y,i,im)); x+=im.width+8; rh=max(rh,im.height)
c=Image.new('RGB',(W,y+rh+14),(40,40,40)); d=ImageDraw.Draw(c)
for x,y,i,im in pos:
    c.paste(im.convert('RGB'),(x,y+12)); d.text((x,y),str(i),fill=(255,255,0))
    for gx in range(0,im.width,20*s//2): d.line([(x+gx,y+10),(x+gx,y+12)],fill=(0,255,0))
c.save(out)
