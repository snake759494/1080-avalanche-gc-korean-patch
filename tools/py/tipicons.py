import numpy as np
from collections import deque
def icons(img, region=(10,168,209,296)):
    a=np.asarray(img.convert('RGBA')).astype(int)
    x0,y0,x1,y1=region
    sub=a[y0:y1,x0:x1,:3]
    bg=np.median(sub.reshape(-1,3),0)
    diff=np.abs(sub-bg).sum(-1)>45
    H,W=diff.shape; lab=np.zeros((H,W),int); comps=[]
    for y in range(H):
        for x in range(W):
            if diff[y,x] and not lab[y,x]:
                q=deque([(y,x)]); lab[y,x]=len(comps)+1; pts=[]
                while q:
                    cy,cx=q.popleft(); pts.append((cy,cx))
                    for dy in(-1,0,1):
                        for dx in(-1,0,1):
                            ny,nx=cy+dy,cx+dx
                            if 0<=ny<H and 0<=nx<W and diff[ny,nx] and not lab[ny,nx]:
                                lab[ny,nx]=len(comps)+1; q.append((ny,nx))
                ys=[p[0] for p in pts]; xs=[p[1] for p in pts]
                comps.append([min(xs)+x0,min(ys)+y0,max(xs)+x0+1,max(ys)+y0+1,len(pts)])
    # merge overlapping/near boxes
    changed=True
    while changed:
        changed=False
        for i in range(len(comps)):
            for j in range(i+1,len(comps)):
                A,B=comps[i],comps[j]
                if A[0]-2<=B[2] and B[0]-2<=A[2] and A[1]-2<=B[3] and B[1]-2<=A[3]:
                    comps[i]=[min(A[0],B[0]),min(A[1],B[1]),max(A[2],B[2]),max(A[3],B[3]),A[4]+B[4]]
                    del comps[j]; changed=True; break
            if changed: break
    res=[c for c in comps if (c[3]-c[1])>=17 or (c[2]-c[0])>=30 and (c[3]-c[1])>=14]
    res.sort(key=lambda c:(c[1]//12,c[0]))
    return [tuple(c[:4]) for c in res]
