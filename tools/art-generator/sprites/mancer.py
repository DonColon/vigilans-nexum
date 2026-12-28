"""The nine mancer classes. The element is in the cut, cloth and colour of the clothes,
not in effects. Team colour: sash, undergarment or stole."""
import sys; M_=sys.modules.get('modular') or sys.modules['__main__']
from units import *
G=lambda n:R[n]; K=M_.K
R['copper']=ramp('43241f 6e3c2c 9c5a3a c47d50 dfa477 f3cfa6'); R['pelt']=ramp('76809a a3adc0 cad1da e2e6e9 f3f4f1 ffffff'); R['soot']=ramp('1e1718 33262a 4a3632 63483c 7e604c 9f8066')
# muted cloth colours per element
R['t_aero']=ramp('45635f 63897f 8ab3a3 afd0bd d0e6d3 eef7e8'); R['t_electro']=ramp('231f3a 352f56 4b4475 655d94 857eb2 aca6d0')
R['t_hydro']=ramp('16303c 214a59 2f6877 448a95 6cadb2 a3d0cd'); R['t_cryo']=ramp('344668 48618a 6383aa 83a4c4 a8c4da cfe0ea')
R['t_geo']=ramp('3b2f22 584630 796242 9a8058 b9a076 d8c49c'); R['t_dendro']=ramp('1f2d1f 314530 486143 63805a 86a077 b0c39d')
R['t_umbra']=ramp('1f1b2a 302a3e 453d55 5b526c 776d88 978ea6')
MANCER={
'pyromancer':K(top='team',pants='soot',boots='blackarm',x=('bare','m_pyro')),
'aeromancer':K(top='t_aero',pants='cream',boots='leather',belt='team',x=('m_aero',)),
'electromancer':K(top='team',jacket='t_electro',pants='blackarm',boots='blackarm',hs='blackarm',belt='copper',x=('m_electro',)),
'hydromancer':K(top='t_hydro',pants='slate',boots='leather',hs='cream',belt='team',x=('m_hydro',)),
'cryomancer':K(top='team',jacket='t_cryo',pants='slate',boots='pelt',belt='leather',x=('m_cryo',)),
'geomancer':K(top='t_geo',pants='soot',boots='leather',broad=1,hs='stone',belt='team',x=('bare','m_geo')),
'dendromancer':K(top='team',jacket='t_dendro',pants='wood',boots='leather',hs='leather',belt='leather',x=('m_dendro',)),
'luxmancer':K(top='lux',robe=1,x=('m_lux',)),
'umbramancer':K(top='team',jacket='t_umbra',pants='blackarm',boots='blackarm',x=('coat:t_umbra','m_umbra'))}
def rock(a,cx,ty,hip,ph,r,h,w0,w1,hem=None,slanted=0,slit=None,up=False):
    """Panel of cloth from the hip down; slanted: the hem falls off to one side"""
    for x in range(int(cx-w1),int(cx+w1)+1):
        t=(x-cx+w1)/(2*w1); hh=int(round(h+slanted*(t-.5)*(-1 if up else 1)))
        for k in range(hh+1):
            hw=w0+(w1-w0)*min(1,k/3)
            if abs(x-cx)>hw or (slit is not None and k>1 and abs(x-slit)<1): continue
            i=4 if x<cx-hw*.45 else 2 if x>cx+hw*.45 else 3
            px(a,x+(ph if k>h-2 and h>5 else 0),hip+k,(hem[4 if x<cx+1 else 3] if hem and k==hh else r[i]))
def coat_tails(a,cx,hip,ph,r,h,w,hem,d,slit):
    """Split skirt: each half follows its leg (same offsets as the legs in person2)"""
    q=d=='q'; m=slit
    for side,o in((0,ph),(1,-ph)):
        x0,x1=(cx-w,m-1) if side==0 else (m+1,cx+w)
        hh=h-(1 if o<0 else 0)                       # a raised leg lifts the hem
        for k in range(hh+1):
            v=int(round(-o*1.8*k/h)) if q else 0
            i0=x0+(1 if k==0 and side==0 else 0); i1=x1-(1 if k==0 and side==1 else 0)
            for x in range(i0,i1+1):
                i=(4 if x<=x0+1 else 3) if side==0 else (2 if x>=x1-1 else 3)
                px(a,x+v,hip+k,hem[4 if side==0 else 3] if hem and k==hh else r[i])
            if side==1 and k<=1: px(a,m,hip+k,r[2])
            elif side==1 and not(q and ph): px(a,m,hip+k,r[0])
def sash(a,cx,hip,mid,up,l=4,r=None):
    e=cx+4 if mid==cx else cx+2                      # in the diagonal view the near arm stays free
    r=r or G('team'); fill(a,cx-4,hip-2,e,hip-1,r[3]); fill(a,cx-4,hip-2,cx-2,hip-2,r[5]); fill(a,e-1,hip-1,e,hip-1,r[2])
    x=mid+1 if not up else cx-2; l and (fill(a,x,hip,x+1,hip+l,r[3]),fill(a,x+1,hip,x+1,hip+l,r[2]))
def back(a,s,d,cx,ty,hip,ph): pass
def front(a,s,d,cx,ty,hip,ph,foot,seat,n,p,mid):
    q=d=='q'; up=d=='u'; far_x,near_x=(cx-6,cx+4) if q else (cx-6,cx+6); arms=((far_x,ph),(near_x,-ph)); T_=G('team')
    below=foot-3 if not seat else hip
    if n=='m_pyro':       # smith: heavy, singed leather apron, forge gloves, hammer
        r=G('soot')
        if up:
            line(a,cx-3,ty+1,cx+3,hip-1,r[3]); line(a,cx+3,ty+1,cx-3,hip-1,r[3]); fill(a,cx-1,hip-1,cx,hip+3,r[3]); px(a,cx-2,hip+1,r[3]); px(a,cx+1,hip+1,r[3])
        else:
            for y in range(ty+2,below+1):
                hw=2 if y<ty+5 else 3 if y<hip else 4
                for x in range(mid-hw,mid+hw+1): px(a,x,y,r[4 if x==mid-hw else 2 if x>=mid+hw-1 else 3])
            fill(a,mid-2,ty,mid-2,ty+1,r[3]); fill(a,mid+2,ty,mid+2,ty+1,r[3]); fill(a,mid-3,hip-1,mid+3,hip-1,r[1]); fill(a,mid-1,ty+3,mid+1,ty+3,r[5])
            if not seat:
                for i,x in enumerate(range(mid-4,mid+5)):  # glowing hem
                    px(a,x,below,G('fire')[[3,2,4,2,3,1,4,2,3][(i+M_.FRAME)%9]]); (i%3==1) and px(a,x,below-1,G('fire')[1])
                for x,y in((-2,3),(2,1),(0,5)): px(a,mid+x,hip+y-1,r[1])
        for x,o in arms: tube(a,[(x,ty+6,1.9),(x,ty+7.6,1.8)],G('leather')); fill(a,int(x)-1,ty+5,int(x)+1,ty+5,G('leather')[5])
        if not seat: hx=cx+5 if not up else cx-6; fill(a,hx,hip,hx,hip+5,G('wood')[4]); fill(a,hx-1,hip-1,hx+2,hip+1,G('iron')[4]); fill(a,hx-1,hip-1,hx+2,hip-1,G('iron')[5])
    if n=='m_aero':       # light and wide: shawl over one side, open sleeves, two long panels
        r=G('t_aero'); c=G('ochre')
        if not seat: rock(a,cx,ty,hip,0,r,6,3.6,6.4 if q and ph>0 else 5,slit=mid+1 if not up else None,up=up)
        for x,o in arms: tube(a,[(x,ty+3,1.8),(x-(.4 if x<cx else -.4),ty+6,2.3)],r,hi=5); fill(a,int(x)-1,ty+8,int(x)+1,ty+8,r[1])
        for k in range(6):          # shawl laid diagonally
            x0,x1=(cx-5,cx+4-k) if not up else (cx-4+k,cx+5)
            x1>=x0 and fill(a,x0,ty+k,x1,ty+k,r[5 if k<2 else 4]); px(a,x1 if not up else x0,ty+k,r[1])
        sash(a,cx,hip,mid,up,5)
    if n=='m_electro':    # tight and angular: short skirt with a stand-up collar and a slanted copper button strip
        r=G('t_electro'); c=G('copper')
        if not up:
            fill(a,mid-2,ty+1,mid+2,hip-2,r[3]); fill(a,mid-2,ty+1,mid-1,hip-2,r[4])
            for k,x in enumerate((2,2,1,1,0,0,-1,-1)): y=ty+1+k; y<hip-1 and (px(a,mid+x,y,c[4]),px(a,mid+x+1,y,T_[3]),px(a,mid+x+2,y,T_[2]))
        else: fill(a,cx,ty+2,cx,hip-2,c[2])
        fill(a,cx-3,ty-1,cx+3,ty,r[2]); fill(a,cx-3,ty-1,cx+3,ty-1,c[4])
        if not seat: coat_tails(a,cx,hip,ph,r,2,4,c,d,mid)
        for x,o in arms: fill(a,int(x)-1,ty+5,int(x)+1,ty+5,c[4]); px(a,int(x)+1,ty+5,c[2])
        fill(a,cx-3,hip-1,cx+(2 if q else 3),hip-1,c[3]); not up and px(a,mid,hip-1,G('ochre')[5])
    if n=='m_hydro':      # short wrap jacket, open at the front, trousers and boots below
        r=G('t_hydro'); c=G('cream')
        if not seat: coat_tails(a,cx,hip,ph,r,3,4,c,d,mid)
        if not up: [px(a,mid-3+k,ty+1+k,c[4]) for k in range(6)]; [px(a,mid+3-k,ty+1+k,c[3]) for k in range(2)]
        else: fill(a,cx-3,ty,cx+3,ty,c[4])
        sash(a,cx,hip,mid,up,0)
        for x,o in arms: fill(a,int(x)-1,ty+5,int(x)+1,ty+6,c[4]); fill(a,int(x)+1,ty+5,int(x)+1,ty+6,c[3])
    if n=='m_cryo':       # thick quilted coat with fur at collar, sleeves and hem
        r=G('t_cryo'); w=G('pelt')
        if not seat: coat_tails(a,cx,hip,ph,r,4,5,w,d,mid)
        fill(a,cx-4,ty+5,cx+4,ty+5,r[2]) if up else None
        tube(a,[(cx-3.6,ty+.4,1.4),(cx,ty+1,1.3),(cx+3.6,ty+.4,1.5)],w)
        for x,o in arms: fill(a,int(x)-1,ty+5,int(x)+1,ty+6,w[4]); px(a,int(x)+1,ty+6,w[1])
        fill(a,cx-4,hip-1,cx+(2 if q else 4),hip-1,G('leather')[3])
    if n=='m_geo':        # heavy and straight: vest with a broad shoulder hem, two layers of skirt
        r=G('t_geo')
        if not seat: coat_tails(a,cx,hip,ph,r,4,5,G('soot'),d,mid)
        tube(a,[(cx-4.6,ty+1.6,2.2),(cx,ty+1,1.8),(cx+4.6,ty+1.6,2.4)],G('stone'))      # shoulder layer of grey felt
        if not up: fill(a,mid-1,ty,mid+1,ty+1,r[5]); px(a,mid,ty+2,r[5])
        sash(a,cx,hip,mid,up,0); not up and fill(a,mid-1,hip-2,mid+1,hip-1,G('stone')[4])
    if n=='m_dendro':     # forest garb: short shoulder collar with a jagged edge, bast belt
        r=G('t_dendro')
        if not seat: coat_tails(a,cx,hip,ph,r,3,4,G('wood'),d,mid)
        for x in range(cx-6,cx+7):
            h=4+[1,0,-1,0][(x-cx)%4]-(abs(x-cx)>5)
            for k in range(h): px(a,x,ty+k,r[5 if k==0 and x<cx+2 else 4 if x<cx-1 else 3 if x<cx+4 else 2])
            px(a,x,ty+h,r[1])
        if not up: fill(a,mid-1,ty,mid+1,ty,r[1]); fill(a,mid,ty+1,mid,ty+2,G('wood')[5])
        fill(a,cx-4,hip-1,cx+(2 if q else 4),hip-1,G('leather')[4])
    if n=='m_lux':        # plain long robe, wide sleeves, stole in the team colour
        l=G('lux')
        for x,o in arms: tube(a,[(x,ty+3,1.8),(x,ty+6,2.2)],l); fill(a,int(x)-1,ty+8,int(x)+1,ty+8,G('ochre')[4])
        if not up:
            for x in(mid-3,mid+2): fill(a,x,ty+1,x+1,hip+(4 if not seat else 0),T_[4 if x<mid else 3]); not seat and fill(a,x,hip+4,x+1,hip+4,G('ochre')[4])
        else:
            for k in range(4): fill(a,cx-4+k,ty+k,cx+4-k,ty+k,T_[3 if k<3 else 2])
    if n=='m_umbra':      # oversized long coat with a high collar
        r=G('t_umbra'); u=G('umbra')
        for x,o in arms: tube(a,[(x,ty+3,2),(x,ty+7,2.1)],r,hi=4)
        fill(a,cx-4,ty-1,cx+4,ty+1,r[3]); fill(a,cx-4,ty-1,cx-1,ty-1,r[4]); fill(a,cx+3,ty-1,cx+4,ty+1,r[1])
        if not up: fill(a,mid-1,ty-1,mid+1,ty+1,u[2]); px(a,mid-3,ty,u[5]); px(a,mid+3,ty,u[5])
    if n in('m_aero','m_electro','m_hydro','m_cryo','m_geo','m_dendro') and not seat:   # hands always lie over the cloth
        for x,o in (arms[1:] if q else arms):
            Y=ty+7+(o>0); X=int(round(x)); k=G('skin_tone'); Y+=n=='m_aero'
            fill(a,X-1,Y,X+1,Y+1,k[4]); px(a,X+1,Y+1,k[2])
def fx(a,s,d,cx,ty,hip,foot,f):
    """a few single pixels per element, drawn after the outline; each element moves differently"""
    X=s.get('x',())
    def P(L,cols,dy,dx=0,n=4,al=255):
        for i,(x,y) in enumerate(L):
            k=(f+i)%n; X_,Y=int(cx+x+dx*k),int(ty+y+dy*k)
            if 0<=X_<48 and 0<=Y<48 and a[Y,X_,3]==0: px(a,X_,Y,cols[k%len(cols)],al)
    if 'm_pyro' in X: P(((-9,12),(9,11),(8,4),(-10,6)),[G('fire')[5],G('fire')[4],G('fire')[3],G('fire')[2]],-2)
    def p(x,y,c,al=255):
        X_,Y=int(cx+x),int(ty+y)
        if 0<=X_<48 and 0<=Y<48 and a[Y,X_,3]==0: px(a,X_,Y,c,al)
    W=G('white')[5]
    if 'm_aero' in X:                 # short streaks of wind drift past horizontally
        for i,(x,y) in enumerate(((7,4),(-13,1),(6,12))):
            k=(f+i)%4
            if k<3: [p(x+k*2+j,y-(j==2),G('aero')[5 if j else 4],230) for j in range(3)]
    if 'm_electro' in X:              # tiny discharge, jumps from place to place
        x,y,g=((8,2,1),(-10,13,-1),(8,10,1),(-10,0,-1))[f]
        [p(x+ox*g,y+oy,G('electro')[c]) for ox,oy,c in((0,0,5),(1,1,4),(0,2,5),(1,3,4))[:4 if f%2==0 else 3]]
    if 'm_hydro' in X:                # drops fall, two pixels tall each
        for i,(x,y) in enumerate(((8,2),(-9,10),(10,7))):
            k=(f+i)%4; Y=y+[0,1,3,5][k]; k<3 and p(x,Y-1,(188,228,240)); p(x,Y,(74,150,196))
    if 'm_cryo' in X:                 # snow sinks slowly and sways
        for i,(x,y) in enumerate(((-9,0),(9,2),(-10,11),(8,9))): k=(f+i)%4; p(x+(k in(1,2)),y+k,W if i%2 else G('cold')[5])
    if 'm_geo' in X:                  # pebbles hop close to the ground
        for i,(x,y) in enumerate(((-9,14),(8,14),(10,13))):
            k=(f+i)%4; p(x,y-[0,2,3,1][k],G('geo')[5 if i%2 else 4]); i==1 and p(x+1,y-[0,2,3,1][k],G('geo')[3])
    if 'm_dendro' in X:               # small leaves sail down at a slant
        for i,(x,y) in enumerate(((7,2),(-11,9),(9,9))):
            k=(f+i)%4; X_=x+[0,1,2,1][k]; Y=y+k; p(X_,Y,(206,224,124)); p(X_+(1 if k%2 else -1),Y+(k%2),G('leaf')[2])
    if 'm_lux' in X:                  # motes of light flare up and fade
        for i,(x,y) in enumerate(((-10,1),(9,4),(-9,13),(9,12))):
            k=(f+i)%4
            if k<3: p(x,y,W)
            if k==1: [p(x+u,y+v,G('lux')[4],200) for u,v in((1,0),(-1,0),(0,1),(0,-1))]
    if 'm_umbra' in X:                # dark shreds come loose from the hem
        for i,(x,y) in enumerate(((-9,14),(8,13),(9,7),(-10,8))): k=(f+i)%4; p(x+(k==2),y-k*2,G('umbra')[[2,3,4,4][k]],[255,255,220,150][k]); k<2 and p(x,y-k*2-1,G('umbra')[3])
M_.TRAITS_H.append(back); M_.TRAITS_V.append(front); M_.FX.append(fx); M_.CLASSES.update(MANCER)
