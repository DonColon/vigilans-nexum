"""Diagonal view (towards the lower left) for figures on foot, riders, mounts and beasts.
The lower right is mirrored from it. Both eyes are visible, the near arm lies in front of the body."""
def head_q(a,s,cx,y,ol=None):
    """Three-quarter head, cx = centre of the head, y = crown"""
    b=np.zeros_like(a); sk=R[s['skin']]; h=R[s['hc']]; st=s['hair']; k=s['head']
    def F(x0,y0,x1,y1,c): fill(b,cx+x0,y+y0,cx+x1,y+y1,c)
    def H_(x0,y0,x1,y1,c): F(x0,y0,x1,y1,h[c])
    # long hair behind
    if k not in('great_helm','hood'):
        L=14 if st in('long','wavy','curly') else 0
        if L:
            H_(2,4,6,L,2); H_(5,5,6,L-1,1); H_(2,6,2,L-1,3); H_(3,L+1,5,L+1,1); H_(-6,4,-6,L-3,2)
            if st!='long':
                for i in range(4,L,3): px(b,cx+7,y+i,h[2]); px(b,cx-7,y+i-1 if i<L-3 else y+8,h[2])
        if st=='ponytail': H_(3,-3,6,-1,3); H_(5,-1,8,5,2); H_(6,6,9,10,1); H_(5,-2,6,3,3); rb=R[s['ribbon'] or 'red']; F(3,-1,4,1,rb[3])
        if st=='braid': H_(3,7,5,15,2); [px(b,cx+4,y+i,h[4]) for i in range(8,15,2)]; [px(b,cx+3,y+i,h[3]) for i in range(9,15,2)]; H_(3,16,4,16,1)
        if st=='bun': H_(0,-3,4,0,2); H_(0,-3,2,-2,4)
    # face
    F(-5,3,2,8,sk[4]); F(-4,9,1,9,sk[3]); F(1,4,2,8,sk[3]); F(-5,4,1,4,sk[3])
    for x in(-4,0): F(x,5,x,6,OUT)
    px(b,cx-3,y+5,R['white'][5]); px(b,cx+1,y+5,R['white'][5]); px(b,cx-3,y+7,sk[5]); F(-3,8,-2,8,sk[2]); F(3,5,3,7,sk[2])
    # hair
    if k not in('great_helm','hood'):
        H_(-3,0,2,0,3); H_(-4,1,4,1,3); H_(-5,2,5,3,3); H_(3,4,5,7,2); H_(5,3,5,7,1); H_(3,8,4,8,1); H_(-6,3,-6,5,2)
        H_(-3,0,0,0,5); H_(-4,1,0,1,4); H_(-5,2,-2,2,4); H_(-5,3,2,3,2); H_(-1,4,2,4,2); px(b,cx-5,y+4,h[2]); H_(3,2,4,3,2)
        if st in('spikes','forward'):
            for x in(-4,-2,0,2): px(b,cx+x,y-1,h[4])
            if st=='spikes': [px(b,cx+x,y-2,h[3]) for x in(-1,2)]; px(b,cx+6,y+2,h[2]); px(b,cx+6,y+5,h[1])
            else: H_(-6,2,-4,3,4)
        if st=='parting': px(b,cx-1,y+1,h[1]); px(b,cx-1,y+2,h[1]); H_(-5,4,-4,4,3); H_(0,4,2,5,3)
        if st in('medium','wavy','long','curly'): H_(-6,3,-6,7,3); H_(3,5,5,9,2); H_(6,5,6,8,1)
        if st=='side': H_(-6,3,-4,5,3); H_(-6,6,-6,8,3)
        if st=='curly': [px(b,cx+x,y-1+(x%2),h[4]) for x in(-4,-2,0,2,4)]; [px(b,cx+6,y+i,h[2]) for i in(3,6)]
    if s['beard'] and k not in('great_helm','hood'): beardf(b,s,cx,y,'q')
    ar=R[s['arm'] or 'iron']; top=R[s['top']]
    if k=='great_helm':
        b[:]=0
        for i in range(11): hw=[3,4,5,5,5,5,5,5,5,4,3][i]; bar(b,cx-hw,y+i,cx+hw-1,y+i,ar,3)
        F(-5,5,0,5,OUT); F(-3,3,-3,9,ar[5]); F(2,3,2,9,ar[2]); [px(b,cx+x,y+8,OUT) for x in(-5,-1)]
        t=R[s['trim']] if s['trim'] else ar; F(-1,-2,2,-1,t[3]); F(3,-1,5,1,t[2]); F(-1,-2,0,-2,t[4])
    if k=='hood':
        c=R[s['cape'] or s['top']]; b[:]=0
        for i in range(12): hw=[2,4,5,6,6,6,6,6,6,6,5,5][i]; bar(b,cx-hw,y-1+i,cx+hw-1,y-1+i,c,3)
        F(-5,3,1,9,c[0]); F(-5,5,0,8,sk[2]); F(-5,4,0,5,sk[0]); F(-4,6,-4,6,OUT); px(b,cx-1,y+6,OUT); F(-4,-1,-1,-1,c[4])
    if k=='helm':
        for i in range(6): hw=[3,4,5,6,6,6][i]; bar(b,cx-hw+(1 if i>2 else 0),y-1+i,cx+hw-1,y-1+i,ar,3)
        F(-5,4,3,4,ar[1]); F(3,4,5,8,ar[2]); F(5,4,5,8,ar[1]); F(-6,4,-6,6,ar[3]); F(-3,0,-1,1,ar[5]); F(-3,4,-2,5,ar[3])
        F(0,-2,4,-1,top[3]); F(4,-1,7,0,top[2]); F(0,-2,2,-2,top[4])
    if k in('captains_hat','hat'):
        c=R['blackarm' if k=='captains_hat' else 'leather']; F(-8,2,6,3,c[3]); F(-8,2,-3,2,c[4]); F(-4,-2,4,1,c[2]); F(-4,-2,0,-1,c[4]); F(4,-1,4,1,c[1]); F(-4,1,4,1,R['ochre'][3] if k=='captains_hat' else c[1])
    if k=='shawl':
        c=R[s['trim'] or 'red']; F(-5,1,4,3,c[3]); F(-4,0,3,0,c[3]); F(-4,0,-1,1,c[4]); F(3,1,5,3,c[2]); F(6,3,7,5,c[2]); px(b,cx+7,y+6,c[1])
    lay(a,b,OUT); return a
def shield_q(a,x,y,c):
    b=np.zeros_like(a)
    for i in range(12): hw=[4,4,4,4,4,4,4,4,3,3,2,1][i]; bar(b,x-hw,y+i,x+hw,y+i,c,3)
    fill(b,x-1,y+1,x-1,y+10,R['ochre'][3]); fill(b,x-3,y+4,x+3,y+4,R['ochre'][3]); fill(b,x-3,y,x+1,y,c[5]); lay(a,b,c[0])
HEADX=0    # head, torso and feet stand on one vertical axis
AX=dict(torso=0.0,leg=0.0)
def body(a,s,d,cx,ty,hip,sw=0,seat=False):
    """Torso, Arme, Weapon, Head. d: q diagonal, d front, u back"""
    ar=R[s['arm']] if s['arm'] else None; top=R[s['top']]; jk=R[s['jacket']] if s.get('jacket') else None; sk=R[s['skin']]; br=.5 if s['broad'] else 0
    sl=ar or jk or top; hs=R[s['hs']] if s.get('hs') else None; q=d=='q'; up=d=='u'; mid=cx-2 if q else cx
    w=s['w']; whand=(cx-7,ty+7) if not up else (cx+7,ty+7)
    def arm(x0,x1,o,r_,near):
        tube(a,[(x0,ty+2,1.9+br),(x1,ty+5+o*.4,1.7+br)],r_); 
        if hs: tube(a,[(x1,ty+5+o*.4,1.6+br),(x1,ty+6+o*.5,1.6+br)],hs)
        X,Y=int(round(x1)),int(ty+7+(o>0)); hc=ar if ar is not None else sk; fill(a,X-1,Y,X+1,Y+1,hc[4 if near else 3]); px(a,X+1,Y+1,hc[2])
    if up and w: weapon(a,w,*whand,'u')
    # far arm (diagonal) behind the torso
    if q: arm(cx-4-br,cx-6,sw,sl,False)
    tb=ar or jk or top
    rx=cx+((.5 if seat else AX['torso']) if q else 0); tube(a,[(rx,ty+2.6,3.9+br),(rx,hip-1.6,3.2+br)],tb,hi=4)
    if not up:
        if ar is not None:
            fill(a,mid-2,ty+2,mid,ty+3,ar[5]); fill(a,cx-3,ty+6,cx+3,ty+6,ar[1])
            if s['trim']: fill(a,mid-1,ty+3,mid,ty+5,R[s['trim']][3])
        elif jk is not None:
            fill(a,mid-1,ty+1,mid+1,hip-2,top[4]); fill(a,mid+1,ty+1,mid+1,hip-2,top[3]); fill(a,mid-2,ty+1,mid-2,hip-2,jk[1]); fill(a,mid+2,ty+1,mid+2,hip-2,jk[1])
        elif not s['robe']: fill(a,mid,ty+2,mid,hip-3,top[2])
        if s['chain']: [px(a,mid-3+i,ty+1+(i in(1,2,3,4))+(i in(2,3)),R['silver'][5 if i%2 else 3]) for i in range(6)]
        if s['collar']: c=R[s['collar']]; fill(a,mid-2,ty+1,mid+1,ty+1,c[4]); px(a,mid,ty+2,c[4])
        if s['trim'] and s['robe']: fill(a,mid-1,ty+1,mid,hip+4,R[s['trim']][3])
        if s['apron']: c=R[s['apron']]; fill(a,mid-2,ty+3,mid+2,hip+3,c[3]); fill(a,mid-2,ty+3,mid-2,hip+3,c[4]); fill(a,mid+2,ty+3,mid+2,hip+3,c[2])
    elif jk is not None or ar is not None: fill(a,cx,ty+2,cx,hip-3,tb[2])
    if not s['robe'] or not s['trim']: 
        fill(a,cx-3,hip-1,cx+3,hip-1,R[s['belt']][3 if s['belt']!=s['top'] else 2]); 
        if not up and not s['robe']: fill(a,mid-1,hip-1,mid,hip-1,R['silver'][4])
    if s.get('crystal') and not up: fill(a,mid-1,ty+2,mid,ty+3,R['ochre'][4])
    if s['cape'] and up: 
        c=R[s['cape']]; tube(a,[(cx,ty+2,4.4+br),(cx,hip+3,5.0+br)],c,hi=4); fill(a,cx-1,ty+5,cx-1,hip+6,c[1]); fill(a,cx+2,ty+6,cx+2,hip+6,c[1])
    if w and q and not seat: weapon(a,w,*whand,'d'); hc=ar if ar is not None else sk; fill(a,whand[0]-1,whand[1],whand[0]+1,whand[1]+1,hc[4])
    if d=='d':
        arm(cx-5-br,cx-6-br,sw,sl,True); arm(cx+5+br,cx+6+br,-sw,sl,False)
        if w: weapon(a,w,*whand,'d'); hc=ar if ar is not None else sk; fill(a,whand[0]-1,whand[1],whand[0]+1,whand[1]+1,hc[4])
    elif up and not s['cape']: arm(cx-5-br,cx-6-br,sw,sl,True); arm(cx+5+br,cx+6+br,-sw,sl,False)
    elif up: whand and fill(a,whand[0]-1,whand[1],whand[0]+1,whand[1]+1,sk[3])
    else: 
        if not seat: arm(cx+4+br,cx+4+br,-sw,sl,True)
    if s['pads']:
        p=R[s['pads']]; pt_=R[s['padtrim']] if s.get('padtrim') else None
        for x,rd in(((cx-5-br,2.2),(cx+4.5+br,2.8)) if q else ((cx-5-br,2.5),(cx+5+br,2.5))):
            tube(a,[(x,ty+1.5,rd),(x,ty+2,rd)],p)
            if pt_: fill(a,int(x-1),int(ty+4),int(x+1),int(ty+4),pt_[4])
    if s.get('shield') and not up: shield_q(a,int(cx+6),ty+3,R[s['shield']])
    if s.get('headless'): return
    head(a,s,d,cx-1 if q and seat else cx+(HEADX if q else 0),ty)
def head(a,s,d,cx,ty):
    q=d=='q'; up=d=='u'
    if q: head_q(a,s,cx,ty-10)   # on foot the head sits centred above the shoulders
    else:
        b=np.zeros_like(a); p=person(dict(s,w=None,cape=s['cape'] if s['head']=='hood' else None),d,'i',0,cx=cx,foot=ty+15,mounted=True,size=a.shape[0])
        lim=ty-1+(6 if s['hair'] in('long','wavy','curly','braid','ponytail') and s['head'] is None else 0); b[:max(0,ty)]=p[:max(0,ty)]
        if lim>ty:
            hset=[tuple(c) for c in R[s['hc']]]; 
            for y in range(ty,min(a.shape[0],ty+6)):
                for x in range(cx-7,cx+8):
                    if 0<=x<a.shape[1] and p[y,x,3] and tuple(int(v) for v in p[y,x,:3]) in hset and (up or abs(x-cx)>=4 or x==cx+3): b[y,x]=p[y,x]
        lay(a,b,OUT)
        if d=='d' and s['beard']=='long': c=np.zeros_like(a); long_beard(c,s,cx,ty-10,False); c[:ty-1]=0; above=a[:ty-1].copy(); lay(a,c,OUT); a[:ty-1]=above   # no outline above the mouth
def person2(s,d,anim,f,cx=16,foot=29,size=32):
    a=np.zeros((size,size,4),np.uint8); walk=anim=='w'; ph=[1,0,-1,0][f] if walk else 0; bob=(0 if f%2==0 else -1) if walk else (0 if f<2 else 1)
    ty=foot-15+bob; hip=foot-7; pt=R[s['pants']]; bt=R[s['boots']]; top=R[s['top']]; q=d=='q'
    if s['cape'] and d!='u':
        c=R[s['cape']]; tube(a,[(cx+(2 if q else 0),ty+3,4.6),(cx+(3 if q else 0)+(ph if q else 0),foot-5,5.2 if not q else 4.6)],c,hi=3)
    if s['robe']:
        tr=R[s['trim']] if s['trim'] else top
        for x in((cx-3-ph,cx+2-ph) if not q else (cx-4-ph,cx+1+ph)): fill(a,x-1,foot-1,x+1,foot,bt[3]); 
        tube(a,[(cx,hip-2,3.6),(cx+(ph*.5),foot-5,4.7)],top,hi=4); 
        m=a[...,3]>0
        for x in range(cx-6,cx+7):
            if a[foot-2,x,3] or a[foot-3,x,3]: px(a,x,foot-2,tr[3 if x<cx+2 else 2]); px(a,x,foot-1,top[1])
        fill(a,cx+1,hip+1,cx+1,foot-4,top[1])
    else:
        legs=((cx-2.4,-1 if q else 0,ph),(cx+2.6,0,-ph))
        for i,(x,dy,o) in enumerate(legs):
            u=1 if o<0 else 0; X=x-(o*1.8 if q else 0)+(AX['leg'] if q else 0); r1=pt if i else pt; 
            tube(a,[(x,hip-1,2.1),(X,foot-4+dy-u,1.7)],r1,hi=4); tube(a,[(X,foot-3.4+dy-u,1.7),(X,foot-1+dy-u,1.6)],bt,hi=4)
            toe=2 if q else 1; fill(a,int(X)-toe,foot-1+dy-u,int(X)+1,foot+dy-u,bt[2]); px(a,int(X)-toe,foot-1+dy-u,bt[4])
            if s['arm'] and s['pads']: px(a,int(X)-1,foot-4+dy-u,R[s['arm']][5]); px(a,int(X),foot-4+dy-u,R[s['arm']][4])
        if s['skirt']:
            u=R[s['under']] if s.get('under') else top; tube(a,[(cx,hip-1,3.4),(cx,hip+1.6,4.6)],u,hi=4); fill(a,cx-1,hip+1,cx-1,hip+5,u[2]); fill(a,cx+2,hip,cx+2,hip+5,u[2])
    body(a,s,d,cx,ty,hip,ph); return a
def rider_q(a,s,cx,sy,nod=0):
    ty=sy-10+nod; pt=R[s['pants']]; bt=R[s['boots']]
    if s['cape']: tube(a,[(cx+3,ty+3,3.4),(cx+7,sy+3,3.2)],R[s['cape']])
    body(a,s,'q',cx,ty,sy,0,True)
    # the near leg lies over the flank
    tube(a,[(cx+3,sy,2.5),(cx+3,sy+4,2.2)],pt); tube(a,[(cx+3,sy+5,1.9),(cx+1,sy+9,1.7),(cx-1,sy+10,1.2)],bt)
    # rein arm
    sl=R[s['arm'] or s.get('jacket') or s['top']]; hc=R[s['arm']] if s['arm'] else R[s['skin']]
    tube(a,[(cx+4,ty+3,2.0),(cx+3,ty+7,1.8),(cx,ty+9,1.6)],sl); fill(a,cx-2,ty+8,cx,ty+9,hc[4])
    if s['pads']: tube(a,[(cx+4.5,ty+1.5,2.9),(cx+5,ty+2.2,2.8)],R[s['pads']])
    # weapon arm to the front
    hx,hy=cx-8,ty+7
    if s['w']!='lance': arm_weapon(a,s,hx,hy)
    tube(a,[(cx-5,ty+3,1.9),(hx,hy-1,1.7)],sl); fill(a,hx-1,hy-1,hx+1,hy+1,hc[4]); px(a,hx+1,hy+1,hc[2])
    if s['pads']: tube(a,[(cx-5,ty+1.5,2.2),(cx-5,ty+2.2,2.2)],R[s['pads']])
def lance_q(a,s,cx,sy,nod):
    if s['w']!='lance': return
    ty=sy-10+nod; hx,hy=cx-7,ty+8; b=np.zeros_like(a); w=R['wood']; sv=R['silver']
    for i in range(-15,13): x,y=hx-i*.72,hy-i*.9; px(b,int(x),int(y),w[5 if i%5 else 3]); px(b,int(x)+1,int(y),w[2])
    X,Y=int(hx-13*.72),int(hy-13*.9)
    for i,(p,q) in enumerate(((0,1),(-1,1),(-1,2),(-1,2),(0,2))): 
        for j in range(p,q+1): px(b,X-3+i+j,Y-4+i,sv[5 if j<=0 else 4 if j==1 else 2])
    outline(b,OUT); over(a,b); hc=R[s['arm'] or s['skin']]; fill(a,hx-1,hy-1,hx+1,hy+1,hc[4]); px(a,hx+1,hy+1,hc[2])
ONLY=None
class Cut(Exception): pass
def rider_oder_cut(a,fn):
    if ONLY is None: fn()
    elif ONLY=='back': raise Cut(a.copy())
def mount_q(s,anim,f):
    a=np.zeros((48,48,4),np.uint8); kin=s['mount']=='kinshi'; m='griffon' if kin else s['mount']; r=R[s['mc']]; HK=R['kinshik'] if kin else R['white']; fr=far(r); mane=R[s.get('mane') or 'hdbrown']; tk=R[s.get('tack') or 'leather']; tr=R['ochre']; wk=anim=='w'
    fly=m!='horse'; hoof=R['dark'] if m!='griffon' else R['ochre']; wr=R['wings'] if m=='pegasus' else R['kinshif'] if kin else R['hbrown']; k=FLAP[f]
    o=-(2+[0,-1,0,1][f]) if fly else (-[0,1,0,1][f] if wk else 0); nod=0 if wk else [0,0,1,1][f]; y=o+nod
    if m=='wyvern':
        mem=R['membran']
        def W_(sg,rx,ry,back):
            Wd=[((0,0),(8,-12),(18,-20),[(17,-7),(10,1),(1,6)]),((0,0),(10,-7),(20,-9),[(17,2),(9,6),(1,7)]),((0,0),(9,1),(17,15),[(11,15),(6,12),(0,8)])][k]
            p=lambda t:(max(1,min(46,rx+sg*t[0])),max(1,ry+t[1]+o)); wing_bat(a,p(Wd[0]),p(Wd[1]),p(Wd[2]),[p(e) for e in Wd[3]],fr if back else r,far(mem) if back else mem)
        W_(-1,18,24,True)
        tube(a,[(31,28+o,4),(37,31+o,2.8),(42,29+o+(f%2),1.8),(45,24+o+(f%2),1)],r); fill(a,44,22+o+(f%2),46,24+o+(f%2),r[4])
        tube(a,[(33,31+o,2.8),(35,36+o,1.8),(33,39+o,1.3)],fr)
        tube(a,[(30,27+o,5.4),(23,28+o,6.4),(19,29+o,6)],r)
        for x0 in(18,26):
            tube(a,[(x0,33+o,2.7),(x0+1,38+o,1.9),(x0-1,41+o,1.4)],r); [px(a,x0-3+2*i,43+o,R['cream'][4]) for i in range(3)]
        for i in range(4): fill(a,15+i//2,28+o+i*2,20-i//2,28+o+i*2,mem[4 if i%2 else 3]); fill(a,15+i//2,29+o+i*2,20-i//2,29+o+i*2,mem[2])
        cloth(a,[(24,24+o),(35,24+o),(36,32+o),(30,35+o),(25,33+o)],tk,tr)
        rider_oder_cut(a,lambda:rider_q(a,s,27,22+o,nod))
        tube(a,[(17,27+o,4.4),(14,24+y,4.1),(13,25+y,4)],r)
        for sg,x0 in((-1,10),(1,17)):
            for i in range(6): fill(a,x0+sg*(i//2),22+y-i,x0+sg*(i//2)+1,22+y-i,R['cream'][4 if i<4 else 2])
        tube(a,[(13,25+y,4.1),(11,30+y,3.3),(9,35+y,2.4)],r); line(a,12,23+y,9,33+y,r[5])
        fill(a,8,27+y,9,27+y,R['fire'][4]); fill(a,14,27+y,15,27+y,R['fire'][4]); px(a,8,28+y,r[0]); px(a,15,28+y,r[0]); px(a,7,36+y,r[0]); px(a,10,36+y,r[0])
        W_(1,31,24,False); return a
    if fly: tp=[(3,5),(1,19),(4,37)][k]; wing_feather(a,(17,25+o),(tp[0],max(2,tp[1]+o)),6.5,far(wr) if m!='pegasus' else [tuple(int(c*.82+p*.18) for c,p in zip(x,H('3a3052'))) for x in wr])
    # tail and hindquarters lie further up on the right
    if kin:
        for i,(x,y_) in enumerate(((46,20),(47,27),(45,34))): tube(a,[(35,26+o,1.8),(41,(26+y_)/2+o,1.7),(x-1,y_+o+(f+i)%2,1.2)],R['kinshif'] if i!=1 else r)
    elif m=='griffon': tube(a,[(35,26+o,1.4),(40,29+o,1.2),(43,25+o+(f%2),1.2)],r); tube(a,[(43,24+o+(f%2),1.9),(44,21+o+(f%2),1.2)],R['hbrown'])
    else: sw=[0,1,2,1][f]; tube(a,[(35,24+o,2),(39,27+o,2.5),(40+sw//2,32+o,2.2),(39+sw,36+o,1.1)],mane)
    st=[2,0,-2,0][f] if wk and not fly else 0; e=0 if not fly else o-1
    if not kin: tube(a,[(35,30+o,2.6),(36-st*.5,35+o,1.7),(35-st,39+e,1.5)],fr)
    if not kin: tube(a,[(29,31+o,3),(30+st*.5,36+o,1.8),(29+st,41+e,1.6)],fr if not fly else r); fill(a,28+st-1,41+e,28+st+2,42+e,hoof[1])
    tube(a,[(32,26+o,5.6),(26,28+o,5.8),(20,30+o,6.3)],r)
    for x0,sg in((16,1),(23,-1)):
        u=2 if wk and not fly and st*sg<0 else 0; b_=-1 if x0==23 else 0
        if fly and x0==16: tube(a,[(16,34+o,2.6),(13,38+o,1.9),(15,41+o,1.5)],r); fill(a,14,41+o,16,42+o,hoof[2]); continue
        tube(a,[(x0,34+o,2.6),(x0,39+o,1.8),(x0-st*sg*.5,43+b_-u+e*(1 if fly else 0),1.6)],r); X=int(x0-st*sg*.5); fill(a,X-2,43+b_-u+e*fly,X+1,44+b_-u+e*fly,hoof[1 if m!='griffon' else 3]); px(a,X-2,43+b_-u+e*fly,hoof[3])
    cloth(a,[(29,23+o),(38,24+o),(38,32+o),(33,34+o),(29,32+o)],tk,tr)
    cloth(a,[(13,28+o),(26,28+o),(26,36+o),(18,39+o),(13,36+o)],tk,tr)
    if m=='griffon': tube(a,[(18,28+o,5.4),(16,23+y,5)],HK); [px(a,14+i*2,30+o+(i%2),HK[2]) for i in range(5)]
    rider_oder_cut(a,lambda:rider_q(a,s,27,22+o,nod))
    if m=='griffon':
        w=HK
        for k_,(x,yy) in enumerate(((21,14),(22,18),(22,22))): poly(a,[(16,yy+y-2),(x+2,yy+y-1),(16,yy+y+4)],lambda X,Y:w[3 if Y<yy+y+1 else 2],w[0])
        tube(a,[(16,22+y,5.2),(14,18+y,5.2)],w); [px(a,12+i*2,26+y+(i%2),w[2]) for i in range(5)]
        fill(a,11,13+y,15,13+y,w[5]); g=R['ochre']
        b=np.zeros_like(a)
        for yy,(x0,x1) in enumerate(((9,14),(8,14),(7,14),(7,13),(7,12),(7,10),(7,9),(8,9))):
            for x in range(x0,x1+1): px(b,x,18+y+yy,g[5 if yy<2 and x<12 else 4 if yy<4 and x<13 else 3 if x<12 else 2])
        px(b,10,20+y,g[1]); fill(b,10,22+y,12,22+y,g[1]); lay(a,b,g[0])
        for x in(9,16): fill(a,x,16+y,x+1,17+y,OUT); px(a,x,17+y,R['fire'][4])
        fill(a,8,15+y,10,15+y,w[2]); fill(a,15,15+y,18,15+y,w[2])
    else:
        tube(a,[(18,28+o,5),(16,21+y,4.2)],r); tube(a,[(18,13+y,1.8),(20,18+y,2.2),(21,24+o,1.9)],mane)
        for x in(11,17): fill(a,x,9+y,x+1,13+y,r[4 if x<14 else 2]); px(a,x,8+y,r[4 if x<14 else 2])
        tube(a,[(15,16+y,4),(13,21+y,3.2),(11,26+y,2.7)],r)
        fill(a,13,11+y,16,13+y,mane[3]); fill(a,13,14+y,14,15+y,mane[2]); line(a,12,17+y,10,24+y,R['white'][4] if m=='horse' else r[5])
        fill(a,10,17+y,10,18+y,OUT); fill(a,16,18+y,16,19+y,OUT); px(a,17,18+y,R['white'][5]); px(a,9,27+y,r[0]); px(a,12,28+y,r[0])
        line(a,9,23+y,14,24+y,tk[3]); line(a,14,24+y,18,17+y,tk[2]); px(a,14,24+y,tr[4]); px(a,9,23+y,tr[4])
    if kin: [poly(a,[(12+i*2,14+y),(15+i*2,14+y),(15+i*2,8+y+i)],lambda X,Y:R['kinshif'][3],R['kinshif'][0]) for i in range(3)]
    if ONLY is None: lance_q(a,s,27,22+o,nod)
    if fly: tp=[(46,4),(47,18),(45,38)][k]; wing_feather(a,(31,25+o),(tp[0],max(2,tp[1]+o)),9,wr)
    return a
def beast_q(anim,f):
    a=np.zeros((48,48,4),np.uint8); dk=[H('0b0a12'),H('16131f'),H('231d31'),H('342b47'),H('4c3f66'),H('6f5c92')]; r=R['umbra']; wk=anim=='w'; b=[0,-1,0,-1][f] if wk else [0,0,1,1][f]; st=[2,0,-2,0][f] if wk else 0; y=b
    tube(a,[(33,25+y,2.6),(39,21+y,2),(43,15+y-(f%2),1.3),(42,11+y-(f%2),.8)],dk)
    tube(a,[(36,30+y,3),(37-st*.5,35,2.1),(35-st,39,2)],far(dk)); tube(a,[(30,31+y,3.6),(31+st*.5,37,2.2),(29+st,41,2.2)],dk)
    tube(a,[(32,27+y,6),(26,27+y,6),(20,28+y,7.6)],dk)
    for x0,sg in((14,1),(24,-1)):
        u=2 if st*sg<0 else 0; dy=-1 if x0==24 else 0; X=x0-st*sg*.5; tube(a,[(x0,31+y,3.4),(x0,37,2.6),(X-1,42+dy-u,2.6)],dk); [fill(a,int(X)-4+i*2,44+dy-u,int(X)-4+i*2,45+dy-u,R['cream'][3]) for i in range(3)]
    for i,(x,yy,h) in enumerate(((22,20,7),(26,20,6),(30,20,5),(34,22,4))): poly(a,[(x-2,yy+y+2),(x+2,yy+y+2),(x+2,yy+y-h)],lambda X,Y,x=x:dk[4 if X<x else 2],dk[0])
    tube(a,[(17,25+y,6),(14,28+y,5.4)],dk)
    for x,s_ in((9,-1),(19,1)): poly(a,[(x-2,23+y),(x+3,23+y),(x+s_*2,14+y)],lambda X,Y:dk[4 if s_<0 else 2],dk[0])
    tube(a,[(13,28+y,4.6),(11,33+y,3.8)],dk); fill(a,7,35+y,14,36+y,dk[0]); [px(a,x,35+y,R['cream'][5]) for x in(7,9,11,13)]; [px(a,x,36+y,R['cream'][4]) for x in(8,12)]
    fill(a,9,31+y,11,31+y,dk[1])
    for x in(8,15): fill(a,x,26+y,x+2,27+y,r[5]); px(a,x,26+y,H('e8d6ff'))
    for x,yy in((25,25),(29,28),(27,31),(33,26)): px(a,x,yy+y,r[4]); px(a,x+1,yy+y,r[3])
    outline(a,H('07060c')); q=rng('bq',f)
    for i in range(7): x=q.randrange(12,40); yy=y+16-q.randrange(0,8)+(f*2)%5; (a[yy,x,3]==0) and (px(a,x,yy,r[4],190),px(a,x,yy+1,r[3],110))
    return a
def golem_q(anim,f):
    a=np.zeros((48,48,4),np.uint8); r=R['cobble']; b=[0,0,1,1][f] if anim!='w' else [0,-1,0,-1][f]; y=10+b; ph=[1,0,-1,0][f] if anim=='w' else 0
    bar(a,3,y+8,9,y+15,far(r),4); bar(a,3,y+16+ph,8,y+21+ph,far(r),3); bar(a,2,y+22+ph,8,y+27+ph,far(r),4)
    bar(a,14,y+22,20,42-(ph<0)*2,r,3); bar(a,25,y+23,32,44-(ph>0)*2,r,3); fill(a,14,y+26,20,y+26,r[1]); fill(a,25,y+27,32,y+27,r[1])
    bar(a,10,y+7,33,y+20,r,3); fill(a,10,y+7,26,y+7,r[5]); fill(a,27,y+7,33,y+20,r[2]); fill(a,10,y+14,33,y+14,r[1]); fill(a,19,y+8,19,y+13,r[1]); bar(a,13,y+20,31,y+24,r,2); fill(a,27,y+7,27,y+20,r[1])
    bar(a,14,y-2,25,y+8,r,4); fill(a,14,y-2,22,y-2,r[5]); fill(a,23,y-1,25,y+8,r[2]); fill(a,14,y+2,22,y+2,r[1])
    for x in(15,20): fill(a,x,y+3,x+1,y+4,R['glow'][5])
    fill(a,14,y+10,19,y+13,R['glow'][4]); fill(a,14,y+10,16,y+10,R['glow'][5]); fill(a,19,y+10,19,y+13,r[1])
    o=-ph; bar(a,33,y+7,42,y+15,r,4); fill(a,33,y+15,42,y+15,r[1]); bar(a,34,y+16+o,41,y+23+o,r,3); bar(a,33,y+24+o,42,y+31+o,r,4); fill(a,33,y+7,33,y+15,r[1])
    q=rng('gm')
    for i in range(16): x,yy=q.randrange(10,42),q.randrange(y+8,y+22); (a[yy,x,3] and px(a,x,yy,R['grass'][2+i%2]))
    return outline(a,r[0])
def wraith_q(d,anim,f):
    s=S(hair='short',hc='white',skin='glow',top='glow',robe=1,head='hood',cape='glow',w='lance',trim='white'); a=person2(s,d,anim,f); a[28:]=0
    for x in range(8,25):
        if (x+f)%3: a[27,x]=0
    outline(a,R['glow'][0]); m=a[...,3]>0; a[m,3]=205; return a
