from lib import *
REG=[]  # (name,img,terrain,group,anim)
NAMES={}
def reg(name,img,terrain=None,group='misc'):
    assert name not in NAMES,name
    NAMES[name]=len(REG); REG.append(dict(name=name,img=img,terrain=terrain,group=group)); return img
G=dict
# =============== 1 grounds ===============
g='ground'
for i in range(8): reg(f'grass{i}',ground(R['grass'],i,3,9 if i<5 else 6,tuft=i>=3,contrast=1 if i%2 else -1),'plain',g)
for i in range(3):
    a=ground(R['grass'],20+i,3,8,True); q=rng('fl',i)
    for k in range(5):
        x,y=q.randrange(2,22),q.randrange(2,21); c=[H('e6dcc4'),H('c9756b'),H('8a86b8')][i]
        px(a,x,y,c);px(a,x+1,y,c);px(a,x,y+1,R['grass'][1]);px(a,x+1,y-1,R['cream'][5])
    reg(f'flowers{i}',a,'plain',g)
for i in range(4): reg(f'grassdry{i}',ground(R['grassdry'],i,3,9,tuft=i>1),'plain',g)
for i in range(4): reg(f'mistgrass{i}',ground(R['mist'],i,2,9,tuft=i>1),'plain',g)
for i in range(4): reg(f'dirt{i}',ground(R['dirt'],i,3,11),'plain',g)
for i in range(4):
    a=ground(R['sand'],i,3,6)
    if i>1:
        for x in range(T):
            y=int(9+i*2+2.2*math.sin(x/T*2*math.pi)); px(a,x,y,R['sand'][2]);px(a,x,y-1,R['sand'][4]);px(a,x,(y+11)%T,R['sand'][2]);px(a,x,(y+10)%T,R['sand'][4])
    reg(f'sand{i}',a,'plain',g)
for i in range(4): reg(f'snow{i}',ground(R['snow'],i,4,7,contrast=-1 if i%2 else 1),'plain',g)
for i in range(4): reg(f'ash{i}',ground(R['ash'],i,2,12),'plain',g)
for i in range(4): reg(f'blackrock{i}',ground(R['umbra'],i,1,9),'plain',g)
for i in range(6): reg(f'cobble{i}',cobbles(R['cobble'],i),'plain',g)
for i in range(3):
    a=cobbles(R['cobble'],10+i); q=rng('moss',i)
    for k in range(16):
        x,y=q.randrange(T),q.randrange(T)
        if tuple(a[y,x,:3])==R['cobble'][2]:
            for d in range(4): wpx(a,x+d,y,R['grass'][2+d%2])
    reg(f'cobble_moss{i}',a,'plain',g)
for i in range(4): reg(f'graystone{i}',slabs(R['stone'],i,3,12),'plain',g)
for i in range(4): reg(f'marblefloor{i}',slabs(R['marble'],i,4,12 if i<2 else 24),'plain',g)
for i in range(4): reg(f'coldfloor{i}',slabs(R['cold'],i,3,24 if i>1 else 12),'plain',g)
for i in range(4): reg(f'darkfloor{i}',slabs(R['dark'],i,2,12),'plain',g)
for i in range(4): reg(f'glowfloor{i}',slabs(R['glow'],i,2,12),'plain',g)
for i in range(4): reg(f'woodfloor{i}',planks(R['wood'],i,3),'plain',g)
for i in range(4): reg(f'deck{i}',planks(R['plank'],i,3),'plain',g)
for i in range(2): reg(f'deckv{i}',planks(R['plank'],8+i,3,True),'plain',g)
def mosaic(r1,r2,kind):
    a=slabs(R['marble'],'m'+str(kind),4,24)
    for y in range(T):
        for x in range(T):
            u,v=abs(x-11.5),abs(y-11.5); d=u+v
            if kind==0 and 7<d<10: a[y,x,:3]=r1[2+(x//2+y//2)%2]
            elif kind==0 and d<=4: a[y,x,:3]=r2[3-(x+y)%2]
            elif kind==1 and max(u,v)>8 and max(u,v)<11 : a[y,x,:3]=r1[2+((x//3+y//3)%2)]
            elif kind==2 and (x//4+y//4)%2: a[y,x,:3]=r1[3] if (x%4 and y%4) else r1[2]
            elif kind==3:
                q=math.hypot(u,v)
                if 7.5<q<10.5:a[y,x,:3]=r1[2+(int(math.degrees(math.atan2(y-11.5,x-11.5))//22)%2)]
                elif q<4.5:a[y,x,:3]=r2[3]
    return a
reg('mosaic_diamond',mosaic(R['blue'],R['ochre'],0),'plain',g); reg('mosaic_border',mosaic(R['blue'],R['ochre'],1),'plain',g)
reg('mosaic_check',mosaic(R['terra'],R['ochre'],2),'plain',g); reg('mosaic_round',mosaic(R['blue'],R['ochre'],3),'plain',g)
reg('checker_dark',mosaic(R['black'],R['ochre'],2),'plain',g)
for i in range(3):
    a=ground(R['sand'],30+i,2,10); reg(f'arenasand{i}',a,'plain',g)
# fields
def field(kind,i=0):
    a=ground(R['dirt'],('f',kind,i),2,6); q=rng('fd',kind,i)
    for y in range(0,T,6):
        a[y+4:y+6,:,:3]=R['dirt'][1]; a[y,:,:3]=R['dirt'][3]
        if kind=='tilled': continue
        for x in range(0,T,3):
            if kind=='wheat':
                for k in range(5): px(a,x+q.randrange(2),y+4-k,R['ochre'][[2,3,3,4,5][k]]); 
                px(a,x+2,y+2,R['ochre'][2]);px(a,x+2,y+3,R['ochre'][1])
            if kind=='crop' and x%6==0:
                for (dx,dy,c) in((1,3,2),(0,2,3),(2,2,3),(1,1,4),(3,3,2),(1,2,4)): px(a,x+dx,y+dy,R['leaf'][c])
    return a
reg('field_tilled',field('tilled'),'plain',g)
for i in range(2): reg(f'field_wheat{i}',field('wheat',i),'plain',g)
reg('field_crop',field('crop'),'plain',g)
# =============== 2 Autotiles ===============
AUTO={}
def autoset(name,fn,terrain,frames=1):
    AUTO[name]={}
    for f in range(frames):
        for m in BLOB:
            n=f'{name}_{m}' if f==0 else f'{name}_{m}~{f}'
            reg(n,fn(m,f),terrain,'auto_'+name)
            if f==0: AUTO[name][m]=n
def soft(tex,edge,wid=4.2,r=8):
    """Ground over ground, the edge dissolves into scattered pixels"""
    def fn(m,f):
        d=SD(m,r); a=new(); q=rng('so',m); t=tex
        for y in range(T):
            for x in range(T):
                v=d[y,x]
                if v>=wid or (v>=wid-1.6 and dither(x,y)) or (1.2<v<wid-1.6 and ((x*5+y*3)%7==0)):
                    a[y,x]=t[y,x]
                    if edge is not None and v<wid+1.2: a[y,x,:3]=edge
        return a
    return fn
autoset('path',soft(ground(R['dirt'],'P',3,10),R['dirt'][2]),'plain')
autoset('sandpatch',soft(ground(R['sand'],'S',3,6),R['sand'][2]),'plain')
autoset('grasspatch',soft(ground(R['grass'],'GP',3,9,True),R['grass'][2]),'plain')
autoset('snowpatch',soft(ground(R['snow'],'N',4,6),R['snow'][2]),'plain')
autoset('scorch',soft(ground(R['ash'],'A',2,10),R['ash'][3]),'plain')
def stonepatch(r,key,tex):
    def fn(m,f):
        d=SD(m,5,.6); a=new()
        for y in range(T):
            for x in range(T):
                v=d[y,x]; lum=tex[y,x]
                if v>=2.6 or (v>=1 and (x//4*3+y//6*5+m)%3==0): 
                    a[y,x]=lum
                    if v<3.4 and not m&S and y>18: a[y,x,:3]=r[1]
        return a
    return fn
autoset('pave',stonepatch(R['cobble'],'pv',cobbles(R['cobble'],'pv')),'plain')
# water: animated, shore with a visible bank at the top
def watertex(r,f,key):
    a=new(); a[...,:3]=r[2]; a[...,3]=255; q=rng('w',key)
    for i in range(9):
        x,y,l=q.randrange(T),q.randrange(T),q.choice((3,4,6)); ph=q.randrange(4)
        c=r[3] if i%3 else r[1]; o=[0,1,2,1][(f+ph)%4]
        for k in range(l): wpx(a,x+k+o,y+(1 if 0<k<l-1 else 0),c)
        if i%3==1 and (f+ph)%4==0: wpx(a,x+1+o,y+1,r[4]); wpx(a,x+2+o,y+1,r[4])
    return a
def waterset(r,bank,quay=False,key='w'):
    tx=[watertex(r,f,key) for f in range(4)]
    def fn(m,f):
        d=SD(m,8 if not quay else 1,1.0 if not quay else 0); M=d>(1.3 if not quay else 0); up=depth(M,m,False); a=new()
        fh=6 if not quay else 9; br=[0,1,1,0][f]
        for y in range(T):
            for x in range(T):
                if not M[y,x]: continue
                u=up[y,x]; v=d[y,x]
                if u<fh:
                    if quay: c=bank[4] if u==0 else bank[1] if (u%4==0 or (x+(u//4)*4)%8==0) else bank[2] if u<fh-2 else bank[1]
                    else: c=bank[4] if u==0 else bank[3] if u==1 else bank[2] if (x*3+u)%5 else bank[1]
                    if u==fh-1: c=bank[0]
                elif u==fh+br//1: c=r[5] if (x+f)%7<5 else r[4]
                elif u<fh+3: c=r[1]
                elif v<2.6 : c=bank[1] if not quay else bank[3] if v<1.5 else bank[1]
                elif v<3.7+br*.6: c=r[4] if (x+y+f)%5<3 else r[3]
                elif v<6 : c=r[3] if (x+y)%2 or v<4.8 else tx[f][y,x,:3]
                else: c=tx[f][y,x,:3]
                a[y,x]=(*[int(q) for q in c],255)
        return a
    return fn
autoset('water',waterset(R['water'],R['dirt']),'water',4)
autoset('sea',waterset(R['sea'],R['sand'],key='s'),'water',4)
autoset('canal',waterset(R['water'],R['stone'],True,'c'),'water',4)
autoset('wharf',waterset(R['sea'],R['marble'],True,'k'),'water',4)
autoset('swamp',waterset(R['swamp'],R['mist'],key='sw'),'water')
# cliffs/rock mass: top surface + lit front
def cliffset(top,rock,H_=13,rough=1.0,rad=7,edge=None):
    def fn(m,f):
        d=SD(m,rad,rough); M=d>.6; dn=depth(M,m,True); a=new()
        for y in range(T):
            for x in range(T):
                if not M[y,x]: continue
                u=dn[y,x]; v=d[y,x]
                if u<H_:
                    k=(x+0); s=(x*7+ (x//5)*3)%11
                    c=2
                    if s in(0,1): c=1
                    if s in(4,5) : c=3
                    if (y+x//4*3)%7==0: c=max(0,c-1)
                    if (y+x//4*3)%7==1: c=min(5,c+1)
                    if u<2: c=0
                    elif u<4: c=max(0,c-1)
                    if u>=H_-1: c=5
                    elif u==H_-2: c=4
                    col=rock[c]
                else:
                    col=top[y,x,:3]
                    if v<2 : col=(edge or rock)[5 if (not m&N and y<5) or x<4 else 3]
                    elif v<3 and (x+y)%2: col=(edge or rock)[3]
                a[y,x]=(*[int(q) for q in col],255)
        return a
    return fn
autoset('cliff',cliffset(ground(R['grass'],'CT',3,8),R['stone'],edge=R['grass']),'wall')
autoset('rockmass',cliffset(ground(R['stone'],'RT',2,10),R['stone']),'wall')
autoset('dune',cliffset(ground(R['sand'],'DT',4,5),R['sand'],9,edge=R['sand']),'mountain')
autoset('snowcliff',cliffset(ground(R['snow'],'ST',4,5),R['cold'],edge=R['snow']),'wall')
autoset('blackcliff',cliffset(ground(R['umbra'],'BT',2,8),R['ash']),'wall')
# top of walls (indoors): dark surface, the front comes from wall_*
def crown(r):
    t=new(); t[...,:3]=r[0]; t[...,3]=255
    def fn(m,f):
        d=SD(m,1,0); a=t.copy()
        for y in range(T):
            for x in range(T):
                v=d[y,x]
                if v<1: a[y,x,:3]=r[1]
                elif v<3: a[y,x,:3]=r[4] if (y<4 or x<4) else r[3]
                elif v<4: a[y,x,:3]=r[2]
                elif v<5: a[y,x,:3]=r[1]
        return a
    return fn
autoset('crown_dark',crown(R['dark']),'wall'); autoset('crown_marble',crown(R['marble']),'wall')
autoset('crown_cold',crown(R['cold']),'wall'); autoset('crown_glow',crown(R['glow']),'wall'); autoset('crown_wood',crown(R['wood']),'wall')
# carpets
def carpet(r,trim):
    def fn(m,f):
        d=SD(m,1,0); a=new()
        for y in range(T):
            for x in range(T):
                v=d[y,x]
                if v<1: continue
                c=r[1] if v<2 else trim if v<4 else r[1] if v<5 else r[2]
                if v>=8 and ((x%12 in(5,6) and y%12 in(5,6)) or (x%12 in(4,7) and y%12 in (5,6) and 0)): c=r[3]
                a[y,x]=(*c,255)
        return a
    return fn
autoset('carpet_red',carpet(R['red'],R['ochre'][3]),'plain'); autoset('carpet_blue',carpet(R['blue'],R['iron'][4]),'plain'); autoset('carpet_black',carpet(R['black'],R['ochre'][3]),'plain')
# abyss and Umbra cracks
def abyss(m,f):
    d=SD(m,6,1.3); M=d>1.5; up=depth(M,m,False); a=new(); u5=R['umbra']; pul=[2,3,4,3][f]
    for y in range(T):
        for x in range(T):
            if not M[y,x]: continue
            u=up[y,x]; v=d[y,x]
            c=R['ash'][3] if u==0 else R['ash'][2 if (x*5+u)%4 else 1] if u<5 else u5[min(5,pul+1)] if u<6 or v<2.6 else u5[pul] if u<8 or v<4 else u5[pul-1] if v<6 or u<11 else u5[1] if v<8.5 else u5[0]
            if v>6 and (x*11+y*7)%53==f*3: c=u5[pul]
            a[y,x]=(*c,255)
    return a
autoset('chasm',abyss,'water',4)
# canopy (dense forest, impassable)
def canopy(r,key):
    big=np.zeros((T*3,T*3,4),np.uint8); q=rng('cp',key); bl=[]
    pts=[(q.uniform(0,T),q.uniform(0,T),q.uniform(6,8)) for _ in range(14)]
    for (x,y,rd) in pts:
        for ox in(0,T,2*T):
            for oy in(0,T,2*T): bl.append((x+ox,y+oy,rd))
    big[...]=(*r[1],255); foliage(big,bl,r,key); tx=big[T:2*T,T:2*T]
    def fn(m,f):
        d=SD(m,9,1.6); M=d>.8; dn=depth(M,m,True); a=new()
        for y in range(T):
            for x in range(T):
                if not M[y,x]: continue
                v=d[y,x]; u=dn[y,x]; c=tx[y,x,:3]
                if u<5: 
                    c=R['wood'][1] if x%8 in(3,4) else r[0]
                elif u<7: c=r[0] if (x+y)%2 else r[1]
                elif v<1.9: c=r[0] if (y>12 or x>12) else r[2]
                elif v<3.4 and (y<8 or x<8): c=r[4] if (x+y)%3 else r[3]
                a[y,x]=(*[int(q) for q in c],255)
        return a
    return fn
for k,r in (('wood_leaf','leaf'),('wood_mist','mist'),('wood_pine','pine')): autoset(k,canopy(R[r],k),'tree')
# =============== 3 nature objects ===============
g='nature'
def tree(r,key,w=2,h=2,trunk='wood'):
    a=new(w,h); W,Hh=w*T,h*T; cx=W/2; q=rng('t',key); t=R[trunk]
    for y in range(int(Hh*.6),Hh-3):
        k=3 if y<Hh-6 else 4
        for x in range(-k+1,k): px(a,int(cx)+x,y,t[3] if x<-1 else t[2] if x<1 else t[1])
    for x in range(-6,7): 
        if x%3==0: px(a,int(cx)+x,Hh-4,t[1])
    rd=W*.2
    bl=[(cx,Hh*.36,W*.3),(cx-W*.21,Hh*.42,rd),(cx+W*.21,Hh*.43,rd),(cx-W*.12,Hh*.24,rd),(cx+W*.13,Hh*.23,rd*.95),(cx,Hh*.55,rd)]
    bl=[(x+q.uniform(-1.5,1.5),y+q.uniform(-1.5,1.5),z) for x,y,z in bl]
    foliage(a,bl,r,key); shadow(a,cx+1,Hh-4,W*.27,4); return a
def pine(r,key,w=1,h=2,snow=False):
    a=new(w,h); W,Hh=w*T,h*T; cx=W//2; q=rng('pi',key)
    fill(a,cx-1,Hh-9,cx+1,Hh-3,R['wood'][1]); fill(a,cx-1,Hh-9,cx-1,Hh-3,R['wood'][2])
    tiers=5; top=3
    for i in range(tiers):
        y0=top+i*(Hh-16)//tiers; hh=(Hh-16)//tiers+7; wd=(3+i*1.9)
        for y in range(hh):
            hw=wd*(y+1)/hh+.8
            for x in range(-int(hw),int(hw)+1):
                v=-x/hw*.6+(.25 if y<hh*.5 else -.35)+q.uniform(-.25,.25)
                c=1 if v<-.5 else 2 if v<.1 else 3 if v<.55 else 4
                if y>=hh-2 : c=0 if (x+i)%3 else 1
                col=r[c]
                if snow and y<hh*.55 and v>-.3: col=R['snow'][5 if v>.2 else 3]
                px(a,cx+x,y0+y,col)
    shadow(a,cx+1,Hh-4,9,3); return a
for i in range(2): reg(f'tree_oak{i}',tree(R['leaf'],i),'tree',g)
reg('tree_autumn',tree(R['autumn'],5),'tree',g)
for i in range(2): reg(f'tree_olive{i}',tree(R['olive'],7+i),'tree',g)
for i in range(2): reg(f'tree_mist{i}',tree(R['mist'],11+i),'tree',g)
reg('tree_great',tree(R['leaf'],'great',3,3),'tree',g)
for i in range(2): reg(f'pine{i}',pine(R['pine'],i),'tree',g)
for i in range(2): reg(f'pine_snow{i}',pine(R['pine'],5+i,snow=True),'tree',g)
def cypress(key):
    a=new(1,2); foliage(a,[(12,10,3.2),(12,16,4.2),(12,22,5),(12,29,5.6),(12,36,5.2)],R['pine'],key,.3); fill(a,11,41,13,44,R['wood'][1]); shadow(a,13,44,8,3); return a
reg('cypress',cypress(1),'tree',g)
def bare(r,key,h=2):
    a=new(1,h) if h==1 else new(2,2); q=rng('ba',key); W=a.shape[1]; Hh=a.shape[0]
    def br(x,y,an,l,wd):
        if l<3: return
        nx,ny=x+math.cos(an)*l,y+math.sin(an)*l
        for k in range(int(wd)): line(a,int(x)+k,int(y),int(nx)+k,int(ny),r[4] if k==0 else r[2] if k<wd-1 else r[1])
        for s in(-1,1): br(nx,ny,an+s*q.uniform(.35,.7),l*q.uniform(.6,.78),max(1,wd-1.4))
    br(W/2-2,Hh-4,-math.pi/2+q.uniform(-.1,.1),Hh*.3,4.5); outline(a,r[0]); shadow(a,W/2,Hh-4,11,3); return a
for i in range(2): reg(f'tree_dead{i}',bare(R['dead'],i),'tree',g)
reg('tree_burnt',bare(R['ash'],9),'tree',g)
def palm(key):
    a=new(2,2); q=rng('pa',key); x=22.
    for y in range(44,14,-1):
        x+=.12 if y<34 else .05
        for k in range(4 if y>38 else 3): px(a,int(x)+k,y,R['ochre'][[4,3,2,1][k]] if y%4 else R['ochre'][1])
    cx,cy=int(x)+1,14
    for an in(-2.9,-2.35,-1.75,-1.2,-.6,-.1,.35,2.8):
        L=17 if abs(an)<2.95 else 14
        for t in range(L):
            X=cx+math.cos(an)*t; Y=cy+math.sin(an)*t*.7+t*t*.032
            for k in range(-1,3):
                if k==2 and t%3==0: continue
                px(a,int(X),int(Y)+k,R['green'][4 if k<0 else 3 if k==0 else 2 if k==1 else 1])
    for d in((-1,1),(1,2),(3,0)): fill(a,cx+d[0],cy+d[1],cx+d[0]+1,cy+d[1]+1,R['autumn'][2])
    outline(a,R['green'][0]); shadow(a,24,44,10,3); return a
for i in range(2): reg(f'palm{i}',palm(i),'tree',g)
# forest cell (walkable, 1 cell)
def forest(r,key,pinef=False):
    a=new(); q=rng('fo',key)
    shadow(a,12,20,11,3,70)
    b=new()
    for (cx,cy) in ((6,8),(17,7),(12,13)):
        cx+=q.randrange(-1,2); fill(b,cx-1,cy+5,cx,cy+8,R['wood'][2]); fill(b,cx+1,cy+5,cx+1,cy+8,R['wood'][1])
        if pinef:
            for y in range(13):
                hw=(y%5+1)*.9+y*.18
                for x in range(-int(hw),int(hw)+1): px(b,cx+x,cy-7+y,r[4 if x<-hw*.4 else 2 if x<hw*.4 else 1] if y%5!=4 else r[0])
        else: foliage(b,[(cx,cy,5.6),(cx-2.5,cy+1.5,3.8),(cx+2.8,cy+1.6,3.8)],r,(key,cx))
    over(a,b); return a
for n_,r,p in (('leaf','leaf',0),('mist','mist',0),('olive','olive',0),('autumn','autumn',0),('pine','pine',1)):
    for i in range(3): reg(f'forest_{n_}{i}',forest(R[r],(n_,i),p),'forest',g)
def bush(r,key,fl=None):
    a=new(); shadow(a,12,19,10,3,70); b=new(); foliage(b,[(7,14,5.5),(16,14,5.6),(12,11,6)],r,key); q=rng('bu',key)
    if fl:
        for i in range(7):
            x,y=q.randrange(5,20),q.randrange(7,17)
            if b[y,x,3]: px(b,x,y,fl);px(b,x+1,y,fl)
    over(a,b); return a
reg('bush0',bush(R['leaf'],0),'bush',g); reg('bush1',bush(R['leaf'],1,H('d9b7a0')),'bush',g); reg('bush_mist',bush(R['mist'],2),'bush',g); reg('bush_dry',bush(R['olive'],3),'bush',g); reg('bush_berry',bush(R['green'],4,R['red'][3]),'bush',g)
def rock(r,key,w=1,h=1,s=1.0,top=None):
    a=new(w,h); W,Hh=w*T,h*T; q=rng('r',key); shadow(a,W/2+1,Hh-5,W*.42*s,4,70); b=np.zeros_like(a)
    for (cx,cy,rx,ry) in ((W*.5,Hh*.55,W*.36*s,Hh*.3*s),(W*.3,Hh*.66,W*.2*s,Hh*.18*s),(W*.72,Hh*.68,W*.18*s,Hh*.16*s)):
        for y in range(Hh):
            for x in range(W):
                dx,dy=(x+.5-cx)/rx,(y+.5-cy)/ry; ang=abs(dx)**1.6+abs(dy)**1.6
                if ang<=1:
                    v=-dx*.55-dy*.8; f=((x*2+y)//5+(x-y)//6)%3
                    c=4 if v>.55 else 3 if v>.1 else 2 if v>-.4 else 1
                    if f==0: c=max(0,c-1)
                    px(b,x,y,(top or r)[5] if v>.8 else r[c])
    outline(b,r[0]); over(a,b); return a
for i in range(2): reg(f'rock{i}',rock(R['stone'],i,s=.85+.15*i),'wall',g)
reg('rock_sand',rock(R['ochre'],3),'wall',g); reg('rock_black',rock(R['ash'],4),'wall',g); reg('rock_snow',rock(R['cold'],5,top=R['snow']),'wall',g)
reg('boulder',rock(R['stone'],6,2,2),'wall',g)
def mountain(r,key,w,h,cap=None):
    a=new(w,h); W,Hh=w*T,h*T; q=rng('mt',key); shadow(a,W/2,Hh-3,W*.48,3,60)
    peaks=[(W*.5,2,W*.5)] + ([(W*.2,Hh*.42,W*.27),(W*.8,Hh*.36,W*.27)] if w>1 else [])
    for (cx,ty,hw) in peaks:
        jag=[q.uniform(-2.2,2.2) for _ in range(Hh+2)]; ridge=cx
        for y in range(int(ty),Hh-2):
            f=max(0,(y-ty)/(Hh-2-ty)); w_=hw*(f**.85); ridge=cx+math.sin(y*.45)*1.6+f*2
            l,ri=int(cx-w_+jag[y//3]*f),int(cx+w_+jag[y//3+1]*f)
            for x in range(max(0,l),min(W,ri)):
                lit=x<ridge+((y//3)%3-1)
                c=(4 if (x*2+y)%9<5 else 3) if lit else (2 if (x-y)%8<5 else 1)
                if (x+y*2)%13==0: c-=1
                col=r[max(0,c)]
                if cap and f<.38+((x*3)%5)*.03: col=cap[5 if lit else 3]
                if x in(l,ri-1): col=r[1]
                px(a,x,y,col)
    return a
for i in range(3): reg(f'mountain{i}',mountain(R['stone'],i,1,1),'mountain',g)
reg('mountain_big',mountain(R['stone'],7,2,2),'mountain',g); reg('mountain_huge',mountain(R['stone'],8,3,3,R['snow']),'mountain',g)
reg('mountain_snow',mountain(R['cold'],9,2,2,R['snow']),'mountain',g); reg('mountain_sand',mountain(R['ochre'],10,2,2),'mountain',g); reg('mountain_black',mountain(R['ash'],11,2,2),'mountain',g)
def small(fn): a=new(); fn(a); return a
def _reeds(a):
    for x,h in((4,12),(7,16),(10,11),(14,15),(17,12),(19,9)):
        line(a,x,21,x+(x%3-1),21-h,R['olive'][3]); line(a,x+1,21,x+1,21-h//2,R['olive'][1]); fill(a,x+(x%3-1),21-h,x+(x%3-1)+1,24-h,R['autumn'][1])
reg('reeds',small(_reeds),None,g)
def _tall(a):
    q=rng('tall')
    for i in range(26):
        x,y=q.randrange(1,23),q.randrange(9,23); h=q.randrange(4,8)
        for k in range(h): px(a,x+(k>h-3)*(i%2),y-k,R['grass'][min(5,1+k*4//h)])
reg('tallgrass',small(_tall),None,g)
def _lily(a):
    for x,y in((6,8),(15,14),(9,18)):
        for dy in range(-2,3):
            for dx in range(-3,4):
                if dx*dx/12+dy*dy/5<=1 and not(dx>0 and dy==0): px(a,x+dx,y+dy,R['green'][3 if dy<1 else 2])
    px(a,15,13,H('e8c9c4'));px(a,16,13,H('f3e4da'));px(a,15,12,H('f3e4da'))
reg('lily',small(_lily),None,g)
def _bones(a):
    c=R['cream']
    for x in(6,10,14): line(a,x,9,x-1,16,c[4]); line(a,x+1,9,x,16,c[2])
    line(a,3,9,18,9,c[4]); line(a,3,10,18,10,c[2]); fill(a,17,6,21,10,c[4]); px(a,19,8,c[0]); fill(a,18,11,20,11,c[3])
reg('bones',small(_bones),None,g)
def _stump(a):
    shadow(a,12,18,8,3); fill(a,7,10,16,17,R['wood'][2]); fill(a,7,10,8,17,R['wood'][3]); fill(a,8,7,15,11,R['wood'][5]); fill(a,10,8,13,10,R['wood'][4]); px(a,11,9,R['wood'][2]); outline(a,R['wood'][0])
reg('stump',small(_stump),'fort',g)
def _log(a):
    shadow(a,12,18,11,3); fill(a,2,10,20,16,R['wood'][3]); fill(a,2,10,20,11,R['wood'][4]); fill(a,2,15,20,16,R['wood'][1]); fill(a,18,10,21,16,R['wood'][5]); fill(a,19,12,20,14,R['wood'][3]); fill(a,6,9,10,10,R['grass'][3]); outline(a,R['wood'][0])
reg('log',small(_log),'wall',g)
# =============== 4 paths, fences, bridges ===============
g='ways'
def linear(name,fn,terrain):
    for m in range(16):
        reg(f'{name}_{m}',fn(m),terrain,'line_'+name)
def fence(m):
    a=new(); w=R['wood']
    def post(x,y): fill(a,x,y-8,x+2,y+2,w[3]); fill(a,x+2,y-8,x+2,y+2,w[1]); fill(a,x,y-9,x+2,y-9,w[5])
    if m&8:
        for y in(7,12): fill(a,0,y,11,y+1,w[4]); fill(a,0,y+2,11,y+2,w[1])
    if m&2:
        for y in(7,12): fill(a,12,y,23,y+1,w[4]); fill(a,12,y+2,23,y+2,w[1])
    if m&1: fill(a,11,0,12,12,w[4]); fill(a,13,0,13,12,w[1])
    if m&4: fill(a,11,12,12,23,w[4]); fill(a,13,12,13,23,w[1]); 
    post(11,14)
    if m&4: post(11,23)
    return a
def lowwall(r):
    def fn(m):
        a=new(); 
        def seg(x0,y0,x1,y1):
            fill(a,x0,y0,x1,y1,r[4]); 
        body=[]
        if m&8: body.append((0,8,14,12))
        if m&2: body.append((9,8,23,12))
        if m&1: body.append((8,0,15,12))
        if m&4: body.append((8,8,15,23))
        body.append((8,8,15,12))
        M=np.zeros((T,T),bool)
        for x0,y0,x1,y1 in body: M[y0:y1+1,x0:x1+1]=1
        for y in range(T):
            for x in range(T):
                if M[y,x]:
                    px(a,x,y,r[4] if (x+y*3)%8 else r[3])
        for x in range(T):
            ys=[y for y in range(T) if M[y,x]]
            if ys and ys[-1]<T-1:
                b=ys[-1]
                for k in range(1,9): 
                    if b+k<T: px(a,x,b+k,r[1] if k==8 or k%4==0 or (x+(k//4)*3)%6==0 else r[2])
            for y in ys:
                if (y>0 and not M[y-1,x]): px(a,x,y,r[5])
                if y+1<T and not M[y+1,x]: px(a,x,y,r[5])
                if (x>0 and not M[y,x-1]): px(a,x,y,r[5])
                if (x+1<T and not M[y,x+1]): px(a,x,y,r[2])
        return a
    return fn
def palisade(m):
    a=new(); w=R['wood']
    def stake(x,y,h):
        for k in range(h): 
            for d in range(4): px(a,x+d,y-k,w[[3,4,2,1][d]])
        px(a,x+1,y-h,w[5]);px(a,x+2,y-h,w[3]); 
    if m&1:
        for y in(9,14): stake(10,y,10)
    if m&8:
        for x in(0,4,8): stake(x,20,15+(x//4%2))
    if m&2 or m==0:
        for x in(12,16,20): stake(x,20,16-(x//4%2))
    stake(10,20,16)
    if m&4: stake(10,23,17)
    if m&10: fill(a,0 if m&8 else 10,12,23 if m&2 else 13,12,w[0]); fill(a,0 if m&8 else 10,11,23 if m&2 else 13,11,w[4])
    return a
def hedge(m):
    a=new(); M=((m&1)*N)|(E_ if m&2 else 0)|(S if m&4 else 0)|(W_ if m&8 else 0); bl=[(12,13,6.5)]
    if m&1: bl+=[(12,6,6.2),(12,0,6.2)]
    if m&4: bl+=[(12,19,6.2),(12,24,6.2)]
    if m&8: bl+=[(5,13,6.2),(0,13,6.2)]
    if m&2: bl+=[(18,13,6.2),(24,13,6.2)]
    return foliage(a,bl,R['green'],('h',m),.3)
linear('fence',fence,'wall'); linear('stonewall',lowwall(R['stone']),'wall'); linear('ruin_wall',lowwall(R['cobble']),'wall'); linear('palisade',palisade,'wall'); linear('hedge',hedge,'wall')
def bridge(r,stone,horiz,part):
    a=planks(r,('br',horiz),3,vertical=horiz) if not stone else slabs(r,('bs',horiz),3,12)
    if horiz:
        if part in('a','s'): fill(a,0,0,23,3,r[4]); fill(a,0,0,23,0,r[5]); fill(a,0,3,23,3,r[1])
        if part in('c','s'):
            fill(a,0,17,23,19,r[4]); fill(a,0,17,23,17,r[5]); fill(a,0,20,23,23,r[1])
            for x in range(3,24,8): fill(a,x,15,x+2,22,r[3]); fill(a,x,15,x+2,15,r[5])
    else:
        if part in('a','s'): fill(a,0,0,3,23,r[4]); fill(a,0,0,0,23,r[5]); fill(a,3,0,3,23,r[1])
        if part in('c','s'): fill(a,20,0,23,23,r[3]); fill(a,20,0,20,23,r[5]); fill(a,23,0,23,23,r[1])
    return a
for nm,r,st in(('wood',R['plank'],0),('stone',R['stone'],1),('marble',R['marble'],1)):
    for hz in(1,0):
        for p in 'asc'[0]+'b'+'c'+'s': reg(f'bridge_{nm}_{"h" if hz else "v"}_{p}',bridge(r,st,hz,p),'plain',g)
def stairs(r,dirv='s'):
    a=new(); a[...,3]=255
    for i in range(6):
        y=i*4; a[y:y+4,:,:3]=r[3]; a[y,:,:3]=r[5]; a[y+3,:,:3]=r[1]; a[y+2,:,:3]=r[2]
    a[:,0:2,:3]=r[2]; a[:,22:,:3]=r[1]
    return a if dirv=='s' else np.transpose(a,(1,0,2)).copy()
for nm in('stone','marble','cold','wood','glow','ash'):
    reg(f'stairs_{nm}',stairs(R[nm]),'plain',g); reg(f'stairs_{nm}_side',stairs(R[nm],'e'),'plain',g)
