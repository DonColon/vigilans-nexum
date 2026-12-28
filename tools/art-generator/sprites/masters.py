"""Master classes: traits per class, described once and combinable with every base body."""
import sys; M_=sys.modules.get('modular') or sys.modules['__main__']
from units import *
K=M_.K; UNIQUE=M_.UNIQUE
G=lambda n:R[n]
def back(a,s,d,cx,ty,hip,ph):
    for e in s.get('x',()):
        n,_,p=e.partition(':'); up=d=='u'
        if n=='rays':
            for i in range(9):
                an=math.pi*(i/8); X,Y=cx+math.cos(an)*(12 if i%2==0 else 10),ty-3-math.sin(an)*(11 if i%2==0 else 9); line(a,int(cx+math.cos(an)*4),int(ty-3-math.sin(an)*4),int(X),int(Y),G('ochre')[4]); line(a,int(cx+math.cos(an)*4)+1,int(ty-3-math.sin(an)*4),int(X)+1,int(Y),G('cream')[5])
        if n=='high_collar' and not up: r=G(p); poly(a,[(cx-8,ty-5),(cx-3,ty-1),(cx+3,ty-1),(cx+9,ty-5),(cx+6,ty+3),(cx-6,ty+3)],lambda x,y:r[4 if x<cx-4 else 3 if x<cx+4 else 2],r[0])
        if n=='ribbons' and not up:
            r=G(p)
            for sg,y in((1,0),(1,4)): tube(a,[(cx+3,ty+3+y,1.5),(cx+8-ph,ty+5+y,1.5),(cx+11-ph,ty+9+y,1)],r)
        if n=='canister' and not up: tube(a,[(cx+6,ty+1,2.6),(cx+6,ty+7,2.6)],G('iron')); fill(a,cx+5,ty-3,cx+7,ty-2,G('ochre')[3])
        if n=='winglets' and not up:
            r=G(p); wing_feather(a,(cx+4,ty+3),(cx+12,ty-3),4,r); wing_feather(a,(cx-3,ty+3),(cx-10,ty-3),3.4,r)
def front(a,s,d,cx,ty,hip,ph,foot,seat,n,p,mid):
    q=d=='q'; up=d=='u'; T_=G('silver'); br=.6 if s['broad'] else 0
    sh=((cx-5.4-br,2.3),(cx+4.9+br,2.9)) if q else ((cx-5.4-br,2.6),(cx+5.4+br,2.6))
    if n=='plate':
        r=G(p); tube(a,[(cx,ty+2.6,3.5+br),(cx,ty+5.4,2.9+br)],r); 
        if not up: fill(a,mid-1,ty+2,mid,ty+3,r[5]); fill(a,cx-3,ty+7,cx+3,ty+7,r[1]); fill(a,mid,ty+1,mid,ty+6,r[2])
    if n=='gorget': r=G(p); fill(a,cx-4,ty-1,cx+4,ty,r[3]); fill(a,cx-4,ty-1,cx,ty-1,r[5]); fill(a,cx+3,ty,cx+4,ty,r[1])
    if n=='large_pads':
        r=G(p)
        for x,rd in sh: tube(a,[(x,ty+.8,rd+.9),(x,ty+2,rd+.7)],r); fill(a,int(x-2),int(ty+4),int(x+2),int(ty+4),G('ochre')[4 if x<cx else 2])
    if n=='tips':
        r=G(p)
        for x,rd in sh:
            sg=-1 if x<cx else 1; poly(a,[(x-2,ty),(x+2,ty),(x+sg*3.5,ty-5)],lambda X,Y:r[5 if X<x else 3],OUT)
    if n=='horns':
        for x,rd in sh:
            sg=-1 if x<cx else 1
            for i in range(6): fill(a,int(x+sg*(1+[0,1,2,2,2,1][i])),ty-1-i,int(x+sg*(1+[0,1,2,2,2,1][i]))+1,ty-1-i,G('cream')[4 if i<4 else 2])
    if n=='feathers':
        r=G(p); 
        for i,x in enumerate(range(cx-7,cx+8,2)): h=3+(i%2); fill(a,x,ty,x+1,ty+h-1,r[4 if x<cx else 3]); px(a,x,ty+h,r[2]); px(a,x+1,ty+h-1,r[2])
        fill(a,cx-5,ty-1,cx+5,ty-1,r[5])
    if n=='flossen':
        r=G(p)
        for x,rd in sh:
            sg=-1 if x<cx else 1; poly(a,[(x,ty-1),(x+sg*6,ty-3),(x+sg*5,ty+2),(x+sg*3,ty+4),(x,ty+4)],lambda X,Y:r[5 if int(Y)%3==0 else 3],r[0])
    if n=='stole' and not(seat and up):
        r=G(p); y1=min(hip+5,foot-2) if not seat else hip-1
        if up: fill(a,cx-4,ty,cx+3,ty+1,r[4]); 
        else:
            for x in(mid-3,mid+2): fill(a,x,ty,x+1,y1,r[4]); fill(a,x+1,ty,x+1,y1,r[3]); fill(a,x,y1,x+1,y1,G('ochre')[4]); px(a,x,ty+4,G('ochre')[3])
    if n=='beads' and not up: 
        for i,(x,y) in enumerate(((-3,1),(-3,3),(-2,4),(-1,5),(1,5),(2,4),(3,3),(3,1))): px(a,mid+x,ty+y,G('leather')[1]); px(a,mid+x,ty+y-0,G('wood' if i%2 else 'cream')[4])
    if n=='fur_shoulder':
        r=G('fur'); x=cx+4.5; tube(a,[(x-2,ty+.5,2),(x,ty+1,2.9),(x+1,ty+4,2.2)],r); [px(a,int(x)-2+i,ty+4+(i%2),r[1]) for i in range(5)]
    if n=='runes' :
        y=foot-3 if not seat else ty+6
        for x,e in zip((cx-5,cx-2,cx+1,cx+4),('fire','aero','water','geo')): fill(a,x,y-1,x+1,y,G(e)[4]); px(a,x,y-1,G(e)[5])
    if n=='flames' and not seat:
        r=G(p)
        for x in range(cx-6,cx+7):
            h=[3,5,2,4,6,3][(x+cx+ph)%6]
            for k in range(h):
                if a[foot-1-k,x,3]: px(a,x,foot-1-k,r[2 if k<h-2 else 4 if k==h-1 else 3])
    if n=='stars' and up:
        for x,y in((-3,4),(1,6),(-1,9),(3,10),(-3,12),(1,14)): (a[min(47,ty+y),cx+x,3]) and px(a,cx+x,ty+y,G('lux')[5])
    if n=='stars' and not up: [px(a,mid+x,ty+y,G('lux')[5]) for x,y in((-2,2),(1,4),(-1,6))]
    if n=='wire' and not seat and not up:
        for i,x in enumerate((cx-9,cx-7,cx-5)): line(a,cx-6,ty+9,x,foot-1,G('silver')[4-i%2])
    if n=='chest_strap': 
        r=G(p); L=[(mid-3,mid+3),(mid+3,mid-3)]
        for x0,x1 in L: line(a,x0,ty+1,x1,hip-2,r[3]); 
        fill(a,mid-1,ty+3,mid,ty+4,T_[4])
    if n=='canister' and up: tube(a,[(cx-2,ty+2,2.2),(cx-2,ty+7,2.2)],G('iron')); tube(a,[(cx+2.5,ty+2,2.2),(cx+2.5,ty+7,2.2)],G('iron')); fill(a,cx-3,ty,cx-1,ty,G('ochre')[4]); fill(a,cx+2,ty,cx+4,ty,G('ochre')[3])
    if n=='pteryges' and not seat:
        r=G('leather')
        for i,x in enumerate(range(cx-5,cx+6,2)): fill(a,x,hip,x+1,hip+3,r[4 if i%2 else 3]); px(a,x,hip+3,G('ochre')[4]); px(a,x+1,hip+3,G('ochre')[2])
    if n in('round_shield','long_shield'):
        r=G(p); x=int(cx+7) if not up else int(cx-7); y=ty+6; b=np.zeros_like(a)
        if n=='round_shield':
            for yy in range(-6,7):
                for xx in range(-6,7):
                    h=math.hypot(xx,yy)
                    if h<=6: px(b,x+xx,y+yy,G('ochre')[4 if xx+yy<0 else 2] if h>4.6 else r[4 if xx+yy<-3 else 3 if xx+yy<4 else 2])
            fill(b,x-1,y-1,x+1,y+1,G('ochre')[4]); px(b,x-1,y-1,G('ochre')[5])
        else:
            for i in range(17): hw=[3,4,4,4,4,4,4,4,4,4,4,4,4,3,3,2,1][i]; bar(b,x-hw,y-6+i,x+hw,y-6+i,r,3); px(b,x-hw,y-6+i,G('silver')[5]); px(b,x+hw,y-6+i,G('silver')[2])
            fill(b,x,y-5,x,y+8,G('silver')[4]); fill(b,x-2,y-1,x+2,y-1,G('silver')[4])
        lay(a,b,OUT)
    if n=='hood_collar': r=G(p); tube(a,[(cx-4,ty+.5,1.8),(cx,ty+1.3,1.8),(cx+4,ty+.5,2)],r)
    if n=='armored_fist' :
        for x in((cx-6,cx+4) if q else (cx-6,cx+6)): x=int(x+(br if x>cx else -br)); fill(a,x-1,ty+5,x+2,ty+8,G('iron')[3]); fill(a,x-1,ty+5,x,ty+5,G('iron')[5]); fill(a,x+2,ty+6,x+2,ty+8,G('iron')[1])
    if n=='net' and not seat and not up:
        for x in range(cx+1,cx+6):
            for y in range(hip-1,hip+5): (x+y)%2==0 and px(a,x,y,G('thatch')[4])
M_.TRAITS_H.append(back); M_.TRAITS_V.append(front)
R['star_blue']=ramp('1a1a3a 2b2c5c 41458a 6168b0 8f96cf c4c9ea')
# base bodies. M main colour, D dark second colour, T metal, C cape
BASES={'':dict(M='team',D='team2',T='iron',C='team2',P='team',x=()),
 'dardan_':dict(M='navy',D='blackarm',T='silver',C='navy',P='silver',x=('cape_hem:silver','thread')),
 'hasan_':dict(M='iron',D='hblack',T='hgray',C='hblack',P='hgray',x=(),broad=1,fur=1),
 'tifa_':dict(M='crimson',D='hdbrown',T='silver',C='crimson',P='crimson',x=('sash_red','gauntlet')),
 'aylin_':dict(M='crimson',D='blackarm',T='blackarm',C='crimson',P='ochre',x=('cape_hem:ochre',))}
# art: lightweight, coat, plate, robe, wild; @X is replaced by the base body's colour
def C(look,weapon,animal,title,x=(),**k): return dict(look=look,weapon=weapon,animal=animal,title=title,x=x,k=k)
MK={
'sword-saint':C('coat','sword',None,'Aetherblade',('stole:cream',),pads='@P'),
'blade-dancer':C('wild','sword',None,'Vortex Reaver',('ribbons:aero','coat_skirt:@M','bandages'),pants='@D'),
'astra-knight':C('plate','sword','horse','Starforged',('stars','gorget:star_blue'),pads='star_blue',cape='star_blue'),
'griffon-lord':C('plate','sword','griffon','Grypharion',('feathers:hbrown',),pads='@P',cape='@C'),
'sentinel':C('plate','lance',None,'Dragoon of Zoah',('long_shield:green','gorget:@T'),pads='green',cape='@C'),
'armored-general':C('plate','lance',None,'Imperator',('large_pads:@T','gorget:@T','plate:@T'),broad=1,cape='red'),
'aegis-knight':C('plate','lance','horse','Oathguard',('long_shield:cold',),pads='cold',cape='white'),
'pegasus-lord':C('plate','lance','pegasus','Elyssar',('feathers:wings',),pads='@P',cape='white'),
'warmonger':C('wild','axe',None,'Ravager',('tips:iron','chest_strap:leather'),broad=1,pads='bloodred',cape='bloodred'),
'spartan':C('wild','axe',None,'Wolf of Sparta',('plate:ochre','pteryges','round_shield:red'),cape='red',pants='leather'),
'colossus-knight':C('plate','axe','horse','Titanheart',('large_pads:dark','tips:silver','plate:dark'),broad=1),
'wyvern-lord':C('plate','axe','wyvern','Drakoryn',('horns','plate:slate'),pads='slate',cape='membran'),
'deadeye':C('coat','bow',None,'Vigilant Outlaw',('quiver','hood_collar:red'),jacket='leather',coat='leather'),
'hunterblade':C('light','bow',None,'Dreadslayer',('quiver','fur_shoulder','pouches'),jacket='forest',cape='forest'),
'pavise-warden':C('plate','bow','horse','Ironbulwark',('long_shield:iron','quiver'),pads='iron'),
'kinshi-lord':C('light','bow','kinshi','Zephyros',('quiver','feathers:kinshif'),jacket='cream',pads='@P'),
'nightveil':C('light','knife',None,'Nocturnal',('hood_collar:purple','pouches'),jacket='blackarm',cape='purple',pants='blackarm',boots='blackarm'),
'puppeteer':C('coat','knife',None,'Whisperer of Varnel',('wire','high_collar:purple'),jacket='purple',coat='purple'),
'enforcer':C('wild','gauntlet',None,'Punisher',('armored_fist','chain'),broad=1,pants='blackarm',boots='blackarm',pads='iron'),
'divine-monk':C('light','battle_staff',None,'Enlightened One',('coat_skirt:cream','beads','stole:cream','bandages'),pants='cream'),
'warfire-vanguard':C('coat','artillery',None,'Hellfire Bastion',('cartridges','canister','gorget:fire'),jacket='hdbrown',coat='hdbrown',pads='fire'),
'siege-breaker':C('plate','artillery',None,'Living Fortress',('large_pads:iron','plate:iron','canister','cartridges'),broad=1),
'behemoth':C('wild','chain',None,'Legiana',('fur_collar','horns','chain'),broad=1,pads='fur',cape='fur'),
'leviathan':C('wild','chain',None,'Lagiacrus',('flossen:sea','net','plate:sea','chain'),pants='sea',boots='sea'),
'celestial-valkyrie':C('plate','sword','horse','Valkyros',('winglets:wings','stole:lux'),pads='@P',cape='white'),
'arch-bishop':C('robe','staff',None,'Voice of Aurevia',('stole:@M','high_collar:cream'),top='white',trim='ochre',cape='cream'),
'arcanist':C('robe','tome_fire',None,'Avatar',('runes','high_collar:@C','beads'),trim='cream',cape='@C'),
'radiant-monarch':C('robe','tome_lux',None,'Aurelius',('rays','large_pads:cream','stole:lux'),trim='ochre',cape='white'),
'shadow-monarch':C('robe','tome_purple',None,'Ashborn',('flames:umbra','tips:umbra','high_collar:umbra'),top='blackarm',trim='purple',cape='umbra'),
}
def build(b,c):
    B=BASES[b]; f=lambda v:B.get(v[1:],v) if isinstance(v,str) and v[:1]=='@' else v
    k=dict(top=B['M'],pants=B['D'],boots='blackarm',hs='leather',belt='leather'); look=c['look']; x=[]
    if b=='tifa_': k['hs']='silver'; k['boots']='leather'
    if look=='coat': k['jacket']=B['D']; x.append('coat')
    if look=='plate': k.update(arm=B['T'],pads=B['P'],boots=B['T'],hs=None)
    if look=='robe': k.update(robe=1,hs=None); 
    if look=='wild': x.append('bare')
    if look=='light': k['jacket']=B['D']
    if B.get('broad'): k['broad']=1
    for n,v in c['k'].items(): k[n]=f(v)
    mt=k.pop('coat',None) or k.get('jacket'); x=['coat:'+mt if e=='coat' else e for e in x]
    # personal figures: the figure's colour leads, the class colour sits in the shoulders and traits
    if b in('dardan_','hasan_') :
        if look in('coat','light') and k.get('jacket')=='cream': k['jacket']=B['D']
        if k.get('cape') in('red','white','cream','forest') : k['cape']=B['C']
        if k.get('top')=='white': k['top']=B['M']
        if b=='dardan_' and 'cape' not in k and look!='wild': k['cape']='navy'
    if b=='aylin_': k['cape']='crimson'; x.append('coat_skirt:crimson')
    x+=[e.split(':')[0]+(':'+f(e.split(':')[1]) if ':' in e else '') for e in c['x']]
    if B.get('fur'):
        if look not in('plate','robe') and not any(e.startswith('plate') for e in x): x.insert(0,'mail_shirt')
        if not any(e.split(':')[0] in('large_pads','feathers','hood_collar','fur_collar','gorget','rays') for e in x): x.append('fur_collar')
    if 'cape' not in k: x=[e for e in x if not e.startswith('cape_hem')]
    return K(**k,x=tuple(x)+tuple(e for e in B['x'] if not(e.startswith('cape_hem') and 'cape' not in k)))
ALL={}
PF={'martial-monk':(K(top='team',pants='cream',belt='team2',hs='iron',x=('bare','sash','beads')),dict(rank='intermediate',weapon='gauntlet',mount=None)),
 'martial-saint':(K(top='team',jacket='cream',pants='cream',belt='team2',hs='iron',pads='team2',x=('coat_skirt:cream','sash','beads')),dict(rank='advanced',weapon='battle_staff',mount=None)),
 'valkyrie':(K(top='team',arm='iron',pads='team',pants='team2',cape='team2',x=('coat_skirt:team',)),dict(rank='advanced',weapon='sword',mount='horse'))}
KL={}
for n,(sp,i) in PF.items(): ALL[n]=sp; KL[n]=dict(i,body=n)
for n,c in MK.items():
    ALL[n]=build('',c); KL[n]=dict(rank='master',body=n,mount=c['animal'],weapon=c['weapon'],title=c['title'])
UNIQUES={u:{} for u in('dardan','hasan','tifa','aylin')}
for u in('dardan','hasan'):
    for n,c in MK.items(): ALL[f'{u}_{n}']=build(u+'_',c); UNIQUES[u][n]=f'{u}_{n}'
for u,n in(('tifa','divine-monk'),('aylin','celestial-valkyrie')): ALL[f'{u}_{n}']=build(u+'_',MK[n]); UNIQUES[u][n]=f'{u}_{n}'
PATHS={'tifa':['martial-monk','martial-saint','divine-monk'],'aylin':['valkyrie','celestial-valkyrie']}
