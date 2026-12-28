import numpy as np, math, random
from PIL import Image
T=24
def H(s): return tuple(int(s[i:i+2],16) for i in (0,2,4))
def ramp(s): return [H(x) for x in s.split()]
# All ramps: dark -> bright, cool shadows, warm highlights, muted
R=dict(
 grass=ramp('2b3f38 3a5641 4d6d48 668553 839c60 a4b577'),
 grassdry=ramp('4a4634 686044 877b52 a49563 bfae78 d6c794'),
 leaf=ramp('1f332f 2c4a3a 3f6343 587d4b 789757 9db36c'),
 olive=ramp('2f3b35 435144 5c6b52 788663 97a37a b6be95'),
 pine=ramp('1a2b30 243d3d 325349 456b55 5f8463 84a27c'),
 mist=ramp('1f2a35 2c3b46 3d5057 53686a 6d8380 8da19a'),
 autumn=ramp('45292a 6b3a2e 93522f b57039 cf9250 e2b673'),
 dead=ramp('2a2328 3f353a 584a4a 74625c 917d70 ae9a88'),
 dirt=ramp('3f3131 5a4539 785d46 977859 b39570 cbb08a'),
 sand=ramp('7d5f4a a07d58 c09d6d d6b782 e5cd9c f1e0b8'),
 snow=ramp('6d7f99 92a5b8 b6c6d1 d2dde2 e6edee f6f8f5'),
 water=ramp('1d3347 27485e 356177 4b7d8e 74a3a8 b5d0c8'),
 sea=ramp('19304a 1f4562 2c607c 407f94 6ba6ac b9d8cd'),
 swamp=ramp('1f2b2c 2c3d38 3e5146 556852 728263 98a27e'),
 cobble=ramp('46404a 625a60 7f7573 9c9088 b8ab9d d0c5b3'),
 stone=ramp('34343f 4c4e59 696c73 888b8c a7a9a4 c6c6bb'),
 dark=ramp('1f1f2a 2f303c 434550 5a5c65 757779 949591'),
 marble=ramp('7a7480 a09a9e c2bbb6 dad4c9 ebe6da f8f5ea'),
 cold=ramp('5a6478 838ea1 aab4c2 c8d0d8 dfe4e8 f3f5f5'),
 plaster=ramp('7c5a4a a37b5c c39c70 d8b888 e7cfa4 f3e3c1'),
 cream=ramp('83705f a99579 c8b694 ddcfaf ebe1c6 f6f0dc'),
 terra=ramp('4f2a2c 74392f 9a4d37 b96845 d08a5d e2ad7e'),
 slate=ramp('232b3d 32405a 465a76 5f7690 8094a6 a8b6bd'),
 black=ramp('15151e 21222d 31323f 464753 5f606a 7f7f84'),
 thatch=ramp('4d3b2e 6c5338 8d7045 aa8c57 c4a970 d9c48f'),
 wood=ramp('2f2224 4a342d 684a38 866347 a37f5b bf9d77'),
 plank=ramp('3d2c2a 5a4034 795842 977354 b38f6b cbab88'),
 red=ramp('3f1a26 65232d 8d3236 b04a44 c96e5c dd9a80'),
 blue=ramp('1b2342 26355f 354d80 4c6b9d 7090b6 a0b7cd'),
 green=ramp('1d3530 2a4f40 3c6c4f 578a60 7fa87a adc79f'),
 purple=ramp('241b38 382a55 513f74 705a92 947fae b9a8c9'),
 ochre=ramp('5a4029 7f5c33 a37a42 c09757 d3b173 e4cc98'),
 iron=ramp('25252f 3a3c49 565a66 787d86 9da2a5 c9ccc8'),
 fire=ramp('6b1f22 a8362a d9622f ee9742 f8c867 fdf0b4'),
 gold=ramp('8a5a1c c2891f f0b92e ffd95a ffec96 fffbe0'),   # ONLY for the Nexus and its bond
 umbra=ramp('0c0a14 17122a 2a1d47 47306e 6f4c98 a585c4'),
 void=ramp('0b0b18 13142a 1e2140 2e3459 4a5279 7a83a5'),
 ash=ramp('17161d 24232b 35333b 4a474d 635f62 827d7c'),
 glow=ramp('6f5c4a 9b8461 c4ab7c dfcb9b f0e2bb fbf5dd'),
 skin=ramp('6b3f3a 9c6350 c98d6d e3b18c f2cfab f9e4c9'),
)
def new(w=1,h=1): return np.zeros((h*T,w*T,4),np.uint8)
# The seeds decide every scattered pixel. These names were translated after the art was made, their seeds were not.
SEEDS={
 'adolla_landscape':'adolla_landschaft','athea_colosseum':'athea_kolosseum','bellum_marketplace':'bellum_marktplatz','emira_imperial_palace':'emira_kaiserpalast',
 'eravan_fortress':'eravan_festung','island_of_the_dajjal':'insel_des_dajjal','kala_harbor':'kala_hafen','sea_battle':'seeschlacht','solmare_oasis':'solmare_oase',
 'temple_light_guardians':'tempel_lichtwaechter','velinor_mist_forest':'velinor_nebelwald','fortress':'festung','ruin':'ruine','village':'dorf'}
def seed(x): return tuple(map(seed,x)) if isinstance(x,tuple) else SEEDS.get(x,x) if isinstance(x,str) else x
def rng(*k): return random.Random(repr(seed(k)))
def fill(a,x0,y0,x1,y1,c,al=255):
    h,w=a.shape[:2]; x0=max(0,x0);y0=max(0,y0);x1=min(w-1,x1);y1=min(h-1,y1)
    if x1>=x0 and y1>=y0: a[y0:y1+1,x0:x1+1]=(*c,al)
def px(a,x,y,c,al=255):
    if 0<=x<a.shape[1] and 0<=y<a.shape[0]: a[y,x]=(*c,al)
def wpx(a,x,y,c): a[y%a.shape[0],x%a.shape[1]]=(*c,255)
def line(a,x0,y0,x1,y1,c):
    n=max(abs(x1-x0),abs(y1-y0),1)
    for i in range(n+1): px(a,round(x0+(x1-x0)*i/n),round(y0+(y1-y0)*i/n),c)
def over(dst,src,x=0,y=0):
    h,w=src.shape[:2]; H_,W_=dst.shape[:2]
    sx=max(0,-x); sy=max(0,-y); ex=min(w,W_-x); ey=min(h,H_-y)
    if ex<=sx or ey<=sy: return dst
    s=src[sy:ey,sx:ex]; d=dst[y+sy:y+ey,x+sx:x+ex]
    al=s[...,3:4].astype(np.int32); da=d[...,3:4].astype(np.int32)
    oa=al+da*(255-al)//255
    rgb=np.where(oa>0,(s[...,:3].astype(np.int32)*al+d[...,:3].astype(np.int32)*da*(255-al)//255)//np.maximum(oa,1),0)
    d[...,:3]=np.clip(rgb,0,255); d[...,3:4]=np.clip(oa,0,255); return dst
def shadow(a,cx,cy,rx,ry,al=80):
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            if ((x-cx)/rx)**2+((y-cy)/ry)**2<=1 and a[y,x,3]==0: a[y,x]=(24,20,40,al)
def outline(a,c):
    s=a[...,3]>200; n=np.zeros_like(s)
    n[1:]|=s[:-1]; n[:-1]|=s[1:]; n[:,1:]|=s[:,:-1]; n[:,:-1]|=s[:,1:]
    m=n&~s; a[m]=(*c,255); return a
# ---------- ground textures
def ground(r,key,base=2,n=16,tuft=False,contrast=1):
    a=new(); g=rng('g',key); a[...,:3]=r[base]; a[...,3]=255
    for i in range(n):
        x,y=g.randrange(T),g.randrange(T); c=r[base+(contrast if g.random()<.5 else -contrast)]
        for k in range(g.choice((2,3,3,4))): wpx(a,x+k,y,c)
        if g.random()<.6:
            for k in range(g.choice((1,2))): wpx(a,x+1+k,y+1,c)
    if tuft:
        for i in range(g.choice((2,3,4))):
            x,y=g.randrange(2,T-3),g.randrange(4,T-2)
            px(a,x,y,r[base-1]);px(a,x+1,y,r[base-2]);px(a,x+2,y,r[base-1]);px(a,x,y-1,r[base+1]);px(a,x+2,y-1,r[base+2]);px(a,x+1,y-2,r[base+2]);px(a,x+1,y-1,r[base+1])
    return a
def cobbles(r,key,base=3):
    """irregular cobblestones, seamless"""
    g=rng('c',key); a=new(); a[...,:3]=r[base-1]; a[...,3]=255
    y=0
    rows=[(0,6),(6,6),(12,6),(18,6)]
    for i,(y,h) in enumerate(rows):
        x=(i%2)*4; end=x+T
        cuts=[]
        ws=g.choice([(8,8,8),(7,9,8),(9,8,7),(8,7,9)])
        for w in ws:
            t=g.choice((0,0,0,0,0,0,1,-1,-1)) ; c=r[min(5,max(1,base+(t>0)-(t<0)*0))]
            if t<0: c=tuple((np.array(r[base])*.6+np.array(r[base-1])*.4).astype(int))
            for yy in range(y,y+h-1):
                for xx in range(x,x+w-1):
                    corner=(xx in(x,x+w-2)) and (yy in(y,y+h-2))
                    if not corner: wpx(a,xx,yy,c)
            for xx in range(x+1,x+w-3): 
                if g.random()<.45: wpx(a,xx,y,r[min(5,base+1)])
            x+=w
    return a
def slabs(r,key,base=3,size=12,joint=None):
    g=rng('s',key); a=new(); a[...,3]=255
    for sy in range(0,T,size):
        for sx in range(0,T,size):
            c=np.array(r[base]) ; 
            if g.random()<.3: c=(c*.7+np.array(r[base-1])*.3).astype(int)
            a[sy:sy+size,sx:sx+size,:3]=c
            a[sy,sx:sx+size,:3]=r[min(5,base+1)]; a[sy:sy+size,sx,:3]=r[min(5,base+1)]
            a[sy+size-1,sx:sx+size,:3]=joint or r[base-1]; a[sy:sy+size,sx+size-1,:3]=joint or r[base-1]
            if g.random()<.35:
                x,y=sx+g.randrange(2,size-4),sy+g.randrange(2,size-3); 
                for k in range(3): px(a,x+k,y+(k>1),r[base-1])
    return a
def planks(r,key,base=3,vertical=False,ph=6):
    g=rng('p',key); a=new(); a[...,3]=255
    for i in range(0,T,ph):
        c=r[base] if g.random()<.7 else tuple((np.array(r[base])*.6+np.array(r[base-1])*.4).astype(int)); a[i:i+ph,:,:3]=c
        a[i,:,:3]=r[base+1]; a[i+ph-1,:,:3]=r[base-2]
        x=g.randrange(T); a[i:i+ph-1,x,:3]=r[base-2]; px(a,(x+2)%T,i+2,r[base-1]); px(a,(x-2)%T,i+2,r[base-1])
        for k in range(2):
            x=g.randrange(T); 
            for q in range(g.choice((3,5,6))): wpx(a,x+q,i+2+g.randrange(2)*0+k,r[base-1])
    return np.transpose(a,(1,0,2)).copy() if vertical else a
def bricks(r,key,w=1,h=1,base=2,bw=8,bh=6,rough=.3):
    g=rng('b',key); a=new(w,h); a[...,3]=255; a[...,:3]=r[base-1]
    W=w*T
    for i,y in enumerate(range(0,h*T,bh)):
        for x in range(-(i%2)*(bw//2),W,bw):
            c=np.array(r[base]); q=g.random()
            if q<rough: c=(c*.65+np.array(r[base-1])*.35).astype(int)
            elif q>1-rough*.6: c=(c*.55+np.array(r[base+1])*.45).astype(int)
            for xx in range(x,x+bw-1):
                for yy in range(y,min(h*T,y+bh-1)): a[yy,xx%W,:3]=c
                a[y,xx%W,:3]=r[base+1]
    return a
# ---------- autotile (47-tile blob)
N,NE,E_,SE,S,SW,W_,NW=1,2,4,8,16,32,64,128
def canon(m):
    if not(m&N and m&E_): m&=~NE
    if not(m&S and m&E_): m&=~SE
    if not(m&S and m&W_): m&=~SW
    if not(m&N and m&W_): m&=~NW
    return m
BLOB=sorted({canon(m) for m in range(256)})
assert len(BLOB)==47
_nz=[0,.3,.9,1.2,.8,.2,-.3,-.6,-.2,.5,1.1,1.3,.7,0,-.5,-.9,-.6,0,.6,.9,.5,.1,-.2,-.1]
def sdf(m,r=8,rough=1.0):
    d=np.full((T,T),99.)
    for y in range(T):
        for x in range(T):
            l,t,ri,b=x+.5,y+.5,T-x-.5,T-y-.5; v=99.
            nx,ny=_nz[x]*rough,_nz[(y+5)%T]*rough
            if not m&N: v=min(v,t-nx)
            if not m&S: v=min(v,b-nx)
            if not m&W_: v=min(v,l-ny)
            if not m&E_: v=min(v,ri-ny)
            for (s1,s2,di,a,c) in ((N,W_,NW,l,t),(N,E_,NE,ri,t),(S,W_,SW,l,b),(S,E_,SE,ri,b)):
                if not m&s1 and not m&s2:
                    if a<r and c<r: v=min(v,r-math.hypot(r-a,r-c)-(nx+ny)*.3)
                elif m&s1 and m&s2 and not m&di: v=min(v,math.hypot(a,c)-.6*rough*0)
            d[y,x]=v
    return d
_sd={}
def SD(m,r=8,rough=1.0):
    k=(m,r,rough)
    if k not in _sd: _sd[k]=sdf(m,r,rough)
    return _sd[k]
def depth(M,m,down):
    """Rows inside the shape up to its upper edge (down=False) / lower edge (True)"""
    d=np.full((T,T),99,int)
    for x in range(T):
        run=99
        rngy=range(T) if not down else range(T-1,-1,-1)
        first=True
        for y in rngy:
            if first and M[y,x]: run=99 if (m&(S if down else N)) else 0
            first=False
            if not M[y,x]: run=-1; continue
            if run==-1: run=0
            d[y,x]=run; run=min(99,run+1)
    return d
def dither(x,y): return (x+y)%2==0
def foliage(a,blobs,r,key,leaf=.22):
    """Masses of foliage: spheres lit from the upper left, in hard steps"""
    g=rng('f',key); h,w=a.shape[:2]; z=np.full((h,w),-1e9); sh=np.zeros((h,w))
    for (cx,cy,rad) in blobs:
        for y in range(max(0,int(cy-rad)-1),min(h,int(cy+rad)+2)):
            for x in range(max(0,int(cx-rad)-1),min(w,int(cx+rad)+2)):
                dx,dy=(x-cx)/rad,(y-cy)/rad; q=dx*dx+dy*dy
                if q<=1.0-(.12 if (x*7+y*5)%3==0 else 0):
                    nz=math.sqrt(max(0,1-q)); zz=nz*rad+cy*.8
                    if zz>z[y,x]: z[y,x]=zz; sh[y,x]=(-dx*.5-dy*.72+nz*.45)
    n=np.array([[g.random() for _ in range(w//2+1)] for _ in range(h//2+1)])
    for y in range(h):
        for x in range(w):
            if z[y,x]>-1e8:
                v=sh[y,x]+(n[y//2,(x+(y//2%2))//2 if (x+(y//2%2))//2<n.shape[1] else -1]-.5)*2*leaf
                i=0 if v<-.35 else 1 if v<.02 else 2 if v<.42 else 3 if v<.78 else 4
                px(a,x,y,r[i])
    m=z>-1e8
    for y in range(h):
        for x in range(w):
            if m[y,x] and ((y+1<h and not m[y+1,x]) or (x>0 and not m[y,x-1]) or (x+1<w and not m[y,x+1])): px(a,x,y,r[0])
    return a
def scale(a,k): return Image.fromarray(np.repeat(np.repeat(a,k,0),k,1))
