"""Packs all tiles into one atlas. Index = row*COLS+column. Objects stay in one piece."""
from additions import *
COLS=48
def pack():
    occ=set(); pos={}; y=0; cur=None; base=[r for r in REG if '~' not in r['name'] and r['group'] not in ADDITIONS]; an=[r for r in REG if '~' in r['name']]
    groups=[]
    for r in base:
        if not groups or groups[-1][0]!=r['group']:
            ex=[g_ for g_ in groups if g_[0]==r['group']]
            if ex: ex[0][1].append(r); continue
            groups.append((r['group'],[]))
        groups[-1][1].append(r)
    groups.append(('animation_frames',an)); groups+=[(n,[r for r in REG if r['group']==n]) for n in ADDITIONS]; info=[]
    top=0
    for gname,rs in groups:
        rs=sorted(rs,key=lambda r:-r['img'].shape[0]) if gname in('nature','object','monument','ship','mechanism') else rs
        start=top; bottom=top
        for r in rs:
            h,w=r['img'].shape[0]//T,r['img'].shape[1]//T; yy=start; done=False
            while not done:
                for xx in range(COLS-w+1):
                    if all((xx+i,yy+j) not in occ for i in range(w) for j in range(h)):
                        for i in range(w):
                            for j in range(h): occ.add((xx+i,yy+j))
                        pos[r['name']]=(xx,yy,w,h); bottom=max(bottom,yy+h); done=True; break
                yy+=1
        info.append((gname,start,bottom)); top=bottom
    return pos,top,info
POS,ROWS,INFO=pack()
ATLAS=np.zeros((ROWS*T,COLS*T,4),np.uint8); TERR={}
for r in REG:
    x,y,w,h=POS[r['name']]; ATLAS[y*T:(y+h)*T,x*T:(x+w)*T]=r['img']
    if r['terrain']:
        for j in range(h):
            for i in range(w):
                if r['img'][j*T:(j+1)*T,i*T:(i+1)*T,3].max()>150: TERR[(y+j)*COLS+x+i]=r['tm'][j][i] if 'tm' in r else r['terrain']
def idx(n,i=0,j=0): x,y,w,h=POS[n]; return (y+j)*COLS+x+i
if __name__=='__main__': print(COLS,ROWS,ATLAS.shape); [print(i) for i in INFO]
