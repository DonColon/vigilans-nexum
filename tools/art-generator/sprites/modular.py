"""Paper doll system: mount, body, head and weapon as layers of their own with anchor points.
All layers are 48x48. Team colour and skin are swapped by way of fixed key colours."""
import units as U
from units import *
import json,os,shutil
Z=48; FOOT=(24,44)
# key colours: they occur nowhere else, so that the swap is unambiguous
def key(r,d): return [tuple(max(0,min(255,c+e)) for c,e in zip(x,d)) for x in r]
R['team']=key(R['blue'],(1,2,1)); R['team2']=key(R['navy'],(2,1,2)); R['skin_tone']=key(R['skin'],(1,-1,2))
TEAM={'blue':('blue','navy'),'red':('red','crimson'),'green':('green','forest'),'yellow':('ochre','leather')}
VIEWS=[('i','q'),('w','d'),('w','q'),('w','u')]
def K(**k): return S(skin='skin_tone',headless=1,**k)
EL=dict(pyromancer='fire',aeromancer='aero',electromancer='electro',hydromancer='water',cryomancer='lightblue',geomancer='geo',dendromancer='leaf',luxmancer='lux',umbramancer='purple')
R['aero']=ramp('24504c 3a7a70 58a592 86c6ae b4dfc9 dcf2e4'); R['electro']=ramp('2d2358 4b3a8c 7358bd 9b84db c2b2ee e6dffb'); R['geo']=ramp('4a3323 6d4d30 95703f b99355 d2b47c e8d5ab'); R['lux']=ramp('847a68 b0a68f d3cab2 e9e3cf f6f2e4 ffffff')
CLASSES={
'citizen':K(top='thatch',jacket='leather',pants='hdbrown'),
'swordsman':K(top='team',pads='leather',pants='team2',hs='leather'),
'lancer':K(top='team',arm='iron',pants='team2',pads='iron',trim='team'),
'axe-fighter':K(top='team',pants='leather',belt='hdbrown',pads='fur',broad=1,hs='leather',x=('bare',)),
'archer':K(top='team',jacket='forest',pants='leather',hs='leather',x=('quiver',)),
'thief':K(top='team',jacket='blackarm',pants='blackarm',boots='blackarm',x=('neckerchief','pouches')),
'martial-artist':K(top='team',pants='cream',boots='leather',belt='team2',x=('bare','sash','bandages')),
'artillerist':K(top='team',jacket='hdbrown',pants='iron',boots='blackarm',hs='leather',x=('cartridges',)),
'tamer':K(top='team',pants='leather',pads='leather',hs='iron',x=('bare','chain')),
'acolyte':K(top='white',robe=1,trim='team',collar='team')}
for k,e in EL.items(): CLASSES[k]=K(top='team',robe=1,trim=e,cape='team2',x=('mage:'+e,))
R['fur']=ramp('3a2c26 5c4637 83684f a98d6c c9b08c e2d0b0')
UNIQUE={ # master class: personal clothes from the wiki, developed further
'dardan':K(top='navy',jacket='blackarm',pants='blackarm',boots='blackarm',pads='silver',padtrim='navy',hs='leather',cape='navy',belt='leather',x=('coat:blackarm','cape_hem:silver','thread')),
'hasan':K(top='iron',arm=None,pants='blackarm',boots='blackarm',pads='silver',hs='leather',broad=1,chain=1,cape='hblack',belt='leather',x=('mail_shirt','fur_collar')),
'tifa':K(top='crimson',pants='hdbrown',boots='leather',hs='silver',pads='crimson',padtrim='silver',belt='leather',x=('coat_skirt:crimson','sash_red','gauntlet')),
'aylin':K(top='crimson',arm='blackarm',pads='ochre',pants='blackarm',boots='blackarm',cape='crimson',trim='ochre',belt='ochre',x=('coat_skirt:crimson','cape_hem:ochre'))}
def extras_back(a,s,d,cx,ty,hip,ph):
    X=s.get('x',())
    if 'quiver' in X and d!='u': _quiver(a,cx+5,ty)
    for g in TRAITS_H: g(a,s,d,cx,ty,hip,ph)
    if 'sash_red' in X and d!='u':
        r=R['bloodred']; tube(a,[(cx+4,hip-1,1.6),(cx+8-ph,hip+4,1.5),(cx+9-ph,hip+7,1)],r)
def _quiver(a,x,ty):
    tube(a,[(x-1,ty+8,2),(x+2,ty+1,2.2)],R['leather']); 
    for i in range(3): px(a,x+1+i,ty-3,R['cream'][5]); px(a,x+1+i,ty-2,R['red'][3]); px(a,x+1+i,ty-1,R['cream'][3])
TRAITS_H=[]; TRAITS_V=[]; FX=[]; FRAME=0
def extras_front(a,s,d,cx,ty,hip,ph,foot,seat=False):
    X=s.get('x',()); q=d=='q'; up=d=='u'; mid=cx-2 if q else cx; sk=R['skin_tone']; W=R['silver']
    for e in X:
        n,_,p=e.partition(':')
        if n=='bare':     # sleeveless: upper arms in the skin colour
            for x,o in(((cx-6,ph),(cx+4,-ph)) if q else ((cx-6,ph),(cx+6,-ph))):
                if q and x<cx and not seat: pass
                br=.5 if s['broad'] else 0; tube(a,[(x+(br if x>cx else -br),ty+3,1.7+br),(x+(br if x>cx else -br),ty+5+o*.4,1.6+br)],sk)
                if s.get('hs'): h=R[s['hs']]; tube(a,[(x+(br if x>cx else -br),ty+6+o*.4,1.5+br),(x+(br if x>cx else -br),ty+6.4+o*.4,1.5+br)],h)
            if s['pads']: 
                r=R[s['pads']]
                for x,rd in(((cx-5.2,2.3),(cx+4.8,2.9)) if q else ((cx-5.3,2.6),(cx+5.3,2.6))): tube(a,[(x,ty+1.4,rd),(x,ty+1.8,rd)],r)
        if n=='bandages':
            for x in((cx-6,cx+4) if q else (cx-6,cx+6)): fill(a,int(x)-1,ty+5,int(x)+1,ty+6,R['cream'][4]); px(a,int(x),ty+5,R['cream'][2])
        if n=='sash':
            r=R['team2']; fill(a,cx-3,hip-2,cx+3,hip-1,r[3]); fill(a,cx-3,hip-2,cx-1,hip-2,r[5])
            if not up: fill(a,mid+1,hip,mid+2,hip+4,r[3]); fill(a,mid+2,hip,mid+2,hip+4,r[2])
            else: fill(a,cx,hip,cx+1,hip+4,r[3])
        if n=='scabbard' : line(a,cx+4,hip-2,cx+7,hip+4,R['leather'][3]); line(a,cx+5,hip-2,cx+8,hip+4,R['leather'][1]); px(a,cx+4,hip-3,W[4])
        if n=='quiver' and up: _quiver(a,cx,ty+1)
        if n=='quiver' and not up: line(a,mid-3,ty+1,mid+3,hip-2,R['leather'][3])
        if n=='neckerchief':
            r=R['team']; fill(a,cx-3,ty-1,cx+3,ty,r[3]); fill(a,cx-3,ty-1,cx-1,ty-1,r[4]); fill(a,cx-2,ty+1,cx+1,ty+1,r[2])
            if up: fill(a,cx+1,ty+1,cx+2,ty+6-ph,r[3]); px(a,cx+2,ty+7-ph,r[2])
            elif q: fill(a,cx+4,ty,cx+6,ty+1,r[3]); fill(a,cx+6,ty+2,cx+7,ty+4,r[2])
        if n=='pouches': 
            for x in(cx-4,cx+2): fill(a,x,hip-1,x+2,hip+1,R['leather'][3]); fill(a,x,hip-1,x+2,hip-1,R['leather'][5]); px(a,x+2,hip+1,R['leather'][1])
        if n=='cartridges' :
            for i in range(7): x,y=(mid-3+i,ty+1+i) if not up else (cx+3-i,ty+1+i); px(a,x,y,R['leather'][3]); px(a,x,y+1,R['leather'][2]); (i%2==0) and px(a,x,y,R['ochre'][4])
            if not up: fill(a,cx+2,hip-1,cx+5,hip+2,R['leather'][2]); fill(a,cx+2,hip-1,cx+5,hip-1,R['leather'][4])
        if n=='chain':
            for i in range(9): x,y=(mid-4+i,ty+2+i*2//3) if not up else (cx+4-i,ty+2+i*2//3); px(a,x,y,W[4 if i%2 else 2]); px(a,x,y+1,W[1])
            for i in range(4): px(a,cx+4,hip+i,W[4 if i%2 else 2])
        if n=='mage':
            r=R[p]
            if up: fill(a,cx-2,ty+5,cx+1,ty+8,r[3]); fill(a,cx-1,ty+4,cx,ty+9,r[4])
            else: fill(a,mid-3,ty,mid+2,ty,r[4]); px(a,mid-1,ty+2,r[5]); px(a,mid,ty+2,r[4]); [px(a,x,ty+1,r[3]) for x in(mid-3,mid+2)]
        if n=='coat' and not seat and not(up and s['cape']):       # long coat skirt
            r=R[p]
            if up: tube(a,[(cx,hip-1,3.6),(cx,hip+3,4.4)],r,hi=4); fill(a,cx,hip+1,cx,hip+6,r[1])
            else:
                for x,o in((cx-4,ph*.5),(cx+3.5,-ph*.5)): tube(a,[(x,hip-1,1.6),(x-o,hip+3.6,1.9)],r,hi=4)
        if n=='coat_skirt' and not seat:
            r=R[p]; L=[(cx-3.6,ph*.6,2),(cx+3.4,-ph*.6,2.2)]       # split skirt, the legs stay visible
            if up: L=[(cx-2.2,ph*.5,2.4),(cx+2.2,-ph*.5,2.4)]
            for x,o,w in L: tube(a,[(x,hip-1,1.5),(x-o,hip+2.6,w*.85)],r,hi=4); s['arm'] and fill(a,int(x-o-1),hip+4,int(x-o+1),hip+4,R['ochre'][3])
        if n=='mail_shirt':
            for y in range(ty+3,hip-2):
                for x in range(mid-2,mid+3):
                    if not up and a[y,x,3]: px(a,x,y,W[4] if (x+y)%2 else W[1])
            for x in range(cx-4,cx+5):
                if a[hip+1,x,3] and not seat and not up: px(a,x,hip,W[3] if x%2 else W[1]); px(a,x,hip+1,W[1] if x%2 else W[3])
        if n=='fur_collar':
            r=R['fur']; tube(a,[(cx-5,ty+.5,1.9),(cx,ty+1,1.6),(cx+5,ty+.5,2.1)],r); [px(a,x,ty+2+(x%2),r[1]) for x in range(cx-5,cx+6,2)]
        if n=='gauntlet':
            for x in((cx-6,cx+4) if q else (cx-6,cx+6)): fill(a,int(x)-1,ty+4,int(x)+1,ty+4,W[5])
        if n=='thread' :    # bright gold: Dardan carries the Nexus
            G=R['gold']
            if up: [px(a,cx+3-i//2,ty+3+i,G[4 if i%3 else 5]) for i in range(10)]
            else: [px(a,mid-3+i//1,ty+2+[0,1,1,2,3,3,4][i],G[4 if i%3 else 5]) for i in range(7)]
        for g in TRAITS_V: g(a,s,d,cx,ty,hip,ph,foot,seat,n,p,mid)
        if n=='cape_hem' and s['cape'] and not seat and d!='d':
            c=[tuple(v) for v in R[s['cape']]]; t=R[p]
            for x in range(cx-8,cx+12):
                ys=[y for y in range(ty,foot+1) if a[y,x,3]>0 and tuple(int(v) for v in a[y,x,:3]) in c]
                if ys and ys[-1]>hip+1: px(a,x,ys[-1],t[4 if x<cx+2 else 2])
def handv(a,s,x,y):
    hc=R[s['arm']] if s['arm'] else R['skin_tone']; fill(a,x-1,y,x+1,y+1,hc[4]); px(a,x+1,y+1,hc[2])
def body_foot(s):
    global FRAME
    """-> back, front (hand over the weapon), anchors per row/frame"""
    H_=np.zeros((Z*4,Z*4,4),np.uint8); V=H_.copy(); an={'head':[],'hand':[]}
    for ri,(anim,d) in enumerate(VIEWS):
        ka,ha=[],[]
        for f in range(4):
            FRAME=f; w=anim=='w'; ph=[1,0,-1,0][f] if w else 0; bob=(0 if f%2==0 else -1) if w else (0 if f<2 else 1); cx,foot=FOOT; ty=foot-15+bob; hip=foot-7
            b=np.zeros((Z,Z,4),np.uint8); extras_back(b,s,d,cx,ty,hip,ph); lay(b,person2(s,d,anim,f,cx,foot,Z),OUT); extras_front(b,s,d,cx,ty,hip,ph,foot); outline(b,OUT)
            for g in FX: g(b,s,d,cx,ty,hip,foot,f)
            hx=cx-7 if d!='u' else cx+7; v=np.zeros_like(b)
            if d!='u': handv(v,s,hx,ty+7)
            H_[ri*Z:ri*Z+Z,f*Z:f*Z+Z]=b; V[ri*Z:ri*Z+Z,f*Z:f*Z+Z]=v; ka.append([cx+0,ty-10]); ha.append([hx,ty+7])
        an['head'].append(ka); an['hand'].append(ha)
    return H_,V,an
SEAT=(24,30)
def body_rider(s):
    global FRAME; FRAME=0
    """Columns: q, d, u. Anchors relative to the seat"""
    H_=np.zeros((Z,Z*3,4),np.uint8); V=H_.copy(); an={'head':[],'hand':[]}
    for i,d in enumerate('qdu'):
        cx,sy=SEAT; b=np.zeros((Z,Z,4),np.uint8); v=b.copy()
        if d=='q':
            ty=sy-10; hx,hy=cx-8,ty+7; extras_back(b,s,d,cx,ty,sy,0); rider_q(b,s,cx,sy,0); extras_front(b,s,d,cx,ty,sy,0,sy+10,True); handv(v,s,hx,hy-1); k=(cx-1,ty-10)
        else:
            ty=sy-8; hx,hy=(cx-7 if d=='d' else cx+7),ty+7
            if s['cape'] and d=='d': tube(b,[(cx,ty+3,4.6),(cx,sy,5)],R[s['cape']],hi=3)
            body(b,s,d,cx,ty,ty+8); extras_front(b,s,d,cx,ty,ty+8,0,sy+10,True); b[sy+3:]=0; k=(cx,ty-10)
            if d=='d': handv(v,s,hx,hy)
        outline(b,OUT); H_[:,i*Z:i*Z+Z]=b; V[:,i*Z:i*Z+Z]=v
        an['head'].append([k[0]-SEAT[0],k[1]-SEAT[1]]); an['hand'].append([hx-SEAT[0],hy-SEAT[1]])
    return H_,V,an
HEAD=(24,16)
def head_sheet(s):
    """Columns q, d, u. HEAD is the crown of the head"""
    o=np.zeros((Z,Z*3,4),np.uint8)
    for i,d in enumerate('qdu'):
        b=np.zeros((Z,Z,4),np.uint8); head(b,dict(s,headless=0,pads=None,padtrim=None,apron=None),d,HEAD[0],HEAD[1]+10); outline(b,OUT); o[:,i*Z:i*Z+Z]=b
    return o
HAND=(24,24)
WEAPONS={'sword':'sword','lance':'lance','axe':'axe','bow':'bow','knife':'knife','gauntlet':'gauntlet','battle_staff':'battle_staff','staff':'staff','chain':'chain','artillery':'artillery','greatsword':'greatsword'}
for e in EL.values(): WEAPONS['tome_'+e]='tome:'+e
def weapon_layer(b,k,d,x,y):
    W=R['silver']; w=R['wood']; i_=R['iron']; sg=1 if d=='u' else -1
    if k=='chain':
        for i in range(8): X=x+sg*int(round(2.6*math.sin(i*.7))); fill(b,X,y-1+i,X+(i%2),y-1+i,W[4 if i%2 else 2])
        X=x+sg*2; fill(b,X-1,y+6,X+2,y+9,i_[3]); fill(b,X-1,y+6,X,y+6,i_[5]); fill(b,X+2,y+8,X+2,y+9,i_[1])
    elif k=='artillery':
        L=14
        for i in range(L):
            X,Y=x+4-i if d!='u' else x-4+i,y+3-i//2
            fill(b,X,Y-1,X,Y+1,[i_[4],i_[3],i_[1]] [0]); px(b,X,Y,i_[3]); px(b,X,Y+1,i_[1])
            if i<6: px(b,X,Y+1,w[3]); px(b,X,Y+2,w[1])
        X=x+4-L if d!='u' else x-4+L; Y=y+3-L//2; fill(b,X-1,Y-2,X+1,Y+2,R['ochre'][3]); fill(b,X-1,Y-2,X+1,Y-2,R['ochre'][5]); fill(b,X,Y-1,X,Y+1,OUT)
    else: weapon(b,k,x,y,d if d=='u' else 'd')
def weapons_sheet(k):
    """Columns q, d, u, mounted (q)"""
    o=np.zeros((Z,Z*4,4),np.uint8); x,y=HAND
    for i,d in enumerate(('q','d','u','r')):
        b=np.zeros((Z,Z,4),np.uint8)
        if d=='r' and k=='lance': b2=np.zeros((Z,Z,4),np.uint8); lance_q(b2,dict(S(),w='lance',arm='iron'),x+7,y+2,0); # the shaft lies over the neck
        if d=='r' and k=='lance':
            b=b2; h=[tuple(v) for v in R['iron']]
            for yy in range(y-1,y+2):
                for xx in range(x-1,x+2): px(b,xx,yy,R['wood'][4])
        elif d=='r' and k in('sword','axe','greatsword'): arm_weapon(b,dict(S(),w=k),x,y)
        elif d=='r' and k=='knife': weapon_layer(b,'knife_r','d',x,y); outline(b,OUT)
        else: weapon_layer(b,k,'d' if d in'qr' else d,x,y); outline(b,OUT)
        o[:,i*Z:i*Z+Z]=b
    return o
ANIMALS={'horse':S(mount='horse',mc='hbrown',mane='hblack',tack='team'),'pegasus':S(mount='pegasus',mc='white',mane='hgray',tack='team'),'griffon':S(mount='griffon',mc='ochre',tack='team'),'wyvern':S(mount='wyvern',mc='slate',tack='team'),'kinshi':S(mount='kinshi',mc='kinshi',tack='team')}
def animal_sheet(s):
    A=np.zeros((Z*4,Z*4,4),np.uint8); B=A.copy(); an=[]
    for ri,(anim,d) in enumerate(VIEWS):
        row=[]
        for f in range(4):
            fn=(lambda:mount_q(s,anim,f)) if d=='q' else (lambda:quad(s,d,anim,f))
            U.ONLY='back'
            try: fn(); raise SystemExit('no garment')
            except U.Cut as e: h=e.args[0]
            U.ONLY='front'; g=fn(); U.ONLY=None
            diff=(g!=h).any(-1)&(g[...,3]>0); v=np.zeros_like(g); v[diff]=g[diff]
            m=v[...,3]>0; n=np.zeros_like(m); n[1:]|=m[:-1]; n[:-1]|=m[1:]; n[:,1:]|=m[:,:-1]; n[:,:-1]|=m[:,1:]
            v[n&~m&(h[...,3]==0)]=(*OUT,255); outline(h,OUT)
            o,nod=U.hover(s,anim,f); X_,Y_=U.SEAT_Q if d=='q' else U.SEAT_D
            row.append([X_,Y_+o+nod]); A[ri*Z:ri*Z+Z,f*Z:f*Z+Z]=h; B[ri*Z:ri*Z+Z,f*Z:f*Z+Z]=v
        an.append(row)
    return A,B,an
def shadow_layer(large):
    b=np.zeros((Z,Z,4),np.uint8); shadow(b,24,44.5,13 if large else 8,3.2 if large else 2.6,90); return b
HEADS={n:s for n,s in P.items()}
GENERIC={'generic_man':S(hc='hdbrown',skin='skin_tone'),'generic_man_blond':S(hc='hblond',hair='forward',skin='skin_tone'),'generic_woman':S(hc='hbrown',hair='braid',skin='skin_tone',fem=1),'generic_woman_short':S(hc='hblack',hair='medium',skin='skin_tone',fem=1),
'generic_bearded':S(hc='hblack',skin='skin_tone',beard='full'),'helm':S(head='helm',arm='iron',top='team',skin='skin_tone'),'great_helm':S(head='great_helm',arm='iron',trim='team',skin='skin_tone'),'hood':S(head='hood',cape='team',skin='skin_tone')}
START=dict(claude='swordsman',dardan='citizen',hasan='citizen',ivan='citizen',leona='citizen',lina='citizen',maksimo='citizen',marven='citizen',mikael='citizen',vector='thief',jessy='electromancer',luca='pyromancer',shira='aeromancer')
WFK=dict(citizen='sword',swordsman='sword',lancer='lance',archer='bow',thief='knife',tamer='chain',artillerist='artillery',acolyte='staff'); WFK['axe-fighter']='axe'; WFK['martial-artist']='gauntlet'
for k,e in EL.items(): WFK[k]='tome_'+e
WU=dict(dardan='sword',hasan='sword',tifa='gauntlet',aylin='sword')
def ramp_hex(n): return ['#%02x%02x%02x'%tuple(c) for c in R[n]]
import masters,mancer
class Build:
    def __init__(s):
        s.kf={}; s.kr={}
        for n,k in list(CLASSES.items())+list(masters.ALL.items()): s.kf[n]=body_foot(k); s.kr[n]=body_rider(k)
        s.head={n:head_sheet(k) for n,k in list(HEADS.items())+list(GENERIC.items())}; s.weapon={n:weapons_sheet(k) for n,k in WEAPONS.items()}; s.animal={n:animal_sheet(k) for n,k in ANIMALS.items()}
        s.shadow_layers=[shadow_layer(0),shadow_layer(1)]
    def color(s,a,team,skin_tone):
        a=a.copy(); M=[]
        for x,y in((R['team'],R[TEAM[team][0]]),(R['team2'],R[TEAM[team][1]]),(R['skin_tone'],R[skin_tone])): M+=list(zip(x,y))
        o=a.copy()
        for x,y in M: o[(a[...,:3]==x).all(-1)&(a[...,3]>0),:3]=y
        return o
    def frame(s,head,body,weapon=None,animal=None,team='blue',skin_tone=None,row=0,f=0):
        """Reference for the engine: this is how the layers are stacked"""
        skin_tone=skin_tone or (HEADS[head]['skin'] if head in HEADS else 'skin'); d=VIEWS[row][1]; v='qdu'.index(d); out=s.shadow_layers[1 if animal else 0].copy(); T_=lambda a,c,r=0:a[r*Z:r*Z+Z,c*Z:c*Z+Z]; o=np.zeros_like(out)
        if animal: A,B,an=s.animal[animal]; sx,sy=an[row][f]; h,vv,k=s.kr[body]; ka=(sx+k['head'][v][0],sy+k['head'][v][1]); ha=(sx+k['hand'][v][0],sy+k['hand'][v][1]); kb=(T_(h,v),T_(vv,v)); off=(sx-SEAT[0],sy-SEAT[1]); over(o,T_(A,f,row))
        else: h,vv,k=s.kf[body]; ka=k['head'][row][f]; ha=k['hand'][row][f]; kb=(T_(h,f,row),T_(vv,f,row)); off=(0,0)
        W=lambda:weapon and over(o,T_(s.weapon[weapon],3 if animal and d=='q' else v),ha[0]-HAND[0],ha[1]-HAND[1])
        if d=='u': W()
        over(o,kb[0],*off); over(o,T_(s.head[head],v),ka[0]-HEAD[0],ka[1]-HEAD[1])
        if animal: over(o,T_(B,f,row))
        if d!='u': W(); over(o,kb[1],*off)
        over(out,s.color(o,team,skin_tone)); return out
def layer_id(n):
    """Name of a head or weapon outside the generator: dashes, tomes named after their element"""
    return TOMES.get(n,n).replace('_','-')
TOMES=dict(tome_fire='tome-pyro',tome_water='tome-hydro',tome_lightblue='tome-cryo',tome_leaf='tome-dendro',tome_purple='tome-umbra')
def export(D,b):
    """Writes all layers and modular.json into the directory D"""
    import json
    for d in('bodies','heads','weapons','mounts'): os.makedirs(f'{D}/{d}',exist_ok=True)
    sv=lambda a,p:Image.fromarray(a).save(p); J=dict(frame=Z,foot=FOOT,seat=SEAT,headAnchor=HEAD,handAnchor=HAND,
      rows=['idle_diagonal','walk_down','walk_diagonal_left','walk_up'],viewPerRow=['q','d','q','u'],views=['q','d','u'],
      drawOrder=dict(front=['shadow','mount_back','body','head','mount_front','weapon','hand'],back=['shadow','mount_back','weapon','body','head','mount_front']),
      sheet=dict(body='rows 0-3 on foot, 4-7 hand on foot, 8 rider (q,d,u), 9 hand of the rider',mount='rows 0-3 back, 4-7 front',head='columns q,d,u',weapon='columns q,d,u,mounted q'),
      colors=dict(key=dict(team=ramp_hex('team'),team2=ramp_hex('team2'),skin=ramp_hex('skin_tone')),team={t:dict(team=ramp_hex(x),team2=ramp_hex(y)) for t,(x,y) in TEAM.items()},skin={h:ramp_hex(h) for h in('skinl','skin','skinb','skind')}),
      bodies={},mounts={},heads={},weapons=[layer_id(n) for n in b.weapon],classes={},uniques=masters.UNIQUES,paths=masters.PATHS)
    for n,(h,v,an) in b.kf.items():
        rh,rv,ra=b.kr[n]; o=np.zeros((Z*10,Z*4,4),np.uint8); o[:Z*4]=h; o[Z*4:Z*8]=v; o[Z*8:Z*9,:Z*3]=rh; o[Z*9:,:Z*3]=rv; sv(o,f'{D}/bodies/{n}.png'); J['bodies'][n]=dict(foot=an,rider=ra)
    for n,(h,v,an) in b.animal.items(): sv(np.concatenate([h,v],0),f'{D}/mounts/{n}.png'); J['mounts'][n]=dict(seat=an)
    for n,a in b.head.items(): sv(a,f'{D}/heads/{layer_id(n)}.png'); J['heads'][layer_id(n)]=dict(skin=HEADS[n]['skin'] if n in HEADS else None)
    for n,a in b.weapon.items(): sv(a,f'{D}/weapons/{layer_id(n)}.png')
    for n in CLASSES: J['classes'][n]=dict(tier='citizen' if n=='citizen' else 'base',body=n,mount=None,weapon=layer_id(WFK[n]))
    for n,c in masters.KL.items(): J['classes'][n]=dict(tier=c['rank'],body=c['body'],mount=c['mount'],weapon=layer_id(c['weapon']),title=c.get('title'))
    sv(b.shadow_layers[0],f'{D}/shadow-small.png'); sv(b.shadow_layers[1],f'{D}/shadow-large.png')
    with open(f'{D}/modular.json','w',encoding='utf-8',newline='\n') as f: json.dump(J,f,ensure_ascii=False)
    return J
if __name__=='__main__':
    import sys
    b=Build()
    def sheet(L,path,cols,k=3,bg=(102,133,83)):
        c=np.zeros((-(-len(L)//cols)*Z,cols*Z,4),np.uint8); c[...]=(*bg,255)
        for i,a in enumerate(L): over(c,a,(i%cols)*Z,(i//cols)*Z)
        scale(c,k).save(path)
    ks=list(CLASSES); hk=['dardan','claude','ivan','hasan','marven','vector','tifa','luca','rohan','leona','luca','shira','jessy','lina','elena','corvan','matteo','kassandra','maike','mikael']
    L=[b.frame(hk[i%len(hk)],k,WFK[k],row=0) for i,k in enumerate(ks)]; L+=[b.frame(hk[i%len(hk)],k,WFK[k],row=3,team='red') for i,k in enumerate(ks)]
    sheet(L,'/tmp/k1.png',10,4)
    import masters
    for bs in('','dardan_','hasan_'):
        L=[b.frame({'':'generic_man','dardan_':'dardan','hasan_':'hasan'}[bs],bs+k,v['weapon'],v['mount']) for k,v in masters.KL.items() if v['rank']=='master']
        if bs=='': L+=[b.frame('tifa','tifa_divine-monk','battle_staff'),b.frame('aylin','aylin_celestial-valkyrie','sword','horse'),b.frame('tifa','martial-monk','gauntlet'),b.frame('tifa','martial-saint','battle_staff'),b.frame('aylin','valkyrie','sword','horse'),b.frame('generic_man','kinshi-lord','bow','kinshi',row=1),b.frame('generic_man','kinshi-lord','bow','kinshi',row=3)]
        sheet(L,f'/tmp/m_{bs or "norm"}.png',8,5)
