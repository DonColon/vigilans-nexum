"""Stocky mounts: the rider sits low, short torso, wings up and back instead of sideways.
Horse about 30, flying mounts about 36 pixels wide. Replaces mount_q and quad (front/back)."""
SEAT_Q=(26,28); SEAT_D=(24,28)
def hover(s,anim,f):
    """-> lift of the animal, nod of the rider"""
    wk=anim=='w'; fly=s['mount']!='horse'
    return (-(2+[0,-1,0,1][f]) if fly else (-[0,1,0,1][f] if wk else 0)),(0 if wk else [0,0,1,1][f])
def _colors(s):
    kin=s['mount']=='kinshi'; m='griffon' if kin else s['mount']; r=R[s['mc']]
    return kin,m,r,far(r),R['kinshik'] if kin else R['white'],R[s.get('mane') or 'hdbrown'],R[s.get('tack') or 'leather'],R['ochre'],R['wings'] if m=='pegasus' else R['kinshif'] if kin else R['hbrown']
def feather(a,root,tip,wid,r):
    """full, short feathered wing: bright leading edge, two layers, stepped flight feathers"""
    rx,ry=root;tx,ty=tip; L=math.hypot(tx-rx,ty-ry); ux,uy=(tx-rx)/L,(ty-ry)/L; nx,ny=-uy,ux
    if (nx if abs(uy)>abs(ux)*1.6 else 0)*(1 if tx>rx else -1)<0 or (abs(uy)<=abs(ux)*1.6 and ny<0): nx,ny=-nx,-ny
    b=np.zeros_like(a)
    for y in range(48):
        for x in range(48):
            t=((x-rx)*ux+(y-ry)*uy)/L; n=(x-rx)*nx+(y-ry)*ny+1.6*math.sin(max(0,min(1,t))*math.pi)
            if -.06<=t<=1.02:
                q=(t*4)%1; mx=wid*(.55+.45*min(1,max(0,t)*2.4))*(1-max(0,t-.45)**1.5*1.75)+.6-(1.7*q if t>.25 else 0)
                if 0<=n<=mx:
                    c=5 if n<1.4 else 4 if n<mx*.5 else 3 if n<mx*.8 else 2
                    if n>mx*.5 and q<.2 and t>.2: c=1
                    px(b,x,y,r[c])
    lay(a,b,r[0])
def wings(a,root,k,sg,r,wid,long=1,o=0,mem=None,front=False):
    """k: 0 top, 1 middle, 2 bottom. sg: direction. front: seen from the front/back"""
    X,Y=root
    if mem is None:
        dx,dy=(((12,-17),(15,-7),(13,7)) if front else ((7,-19),(11,-12),(12,4)))[k]
        feather(a,(X,Y+o),(X+sg*dx*long,max(2,Y+dy*long+o)),wid,r); return
    F=(((0,0),(6,-11),(12,-17),[(13,-8),(8,-2),(1,4)]),((0,0),(8,-8),(14,-9),[(14,0),(8,3),(1,5)]),((0,0),(8,-1),(13,9),[(9,10),(5,9),(0,7)]))[k]
    e=1.08 if front else 1; p=lambda t:(X+sg*t[0]*e*long,max(1,Y+t[1]*long+o)); wing_bat(a,p(F[0]),p(F[1]),p(F[2]),[p(x) for x in F[3]],r,mem)
def mount_q(s,anim,f):
    a=np.zeros((48,48,4),np.uint8); kin,m,r,fr,HK,mane,tk,tr,wr=_colors(s); wk=anim=='w'; fly=m!='horse'; hoof=R['dark'] if m!='griffon' else R['ochre']; k=FLAP[f]
    o,nod=hover(s,anim,f); y=o+nod; cx,sy=SEAT_Q; mem=R['membran']; rider=lambda:rider_q(a,s,cx,sy+o,nod); st=[2,0,-2,0][f] if wk and not fly else 0
    if m=='wyvern':
        wings(a,(19,28),k,-1,fr,0,.68,o,far(mem))
        t=f%2; tube(a,[(31,32+o,3.4),(35,34+o,2.3),(38,31+o+t,1.6),(39,28+o+t,.9)],r); fill(a,38,26+o+t,40,28+o+t,r[4])
        tube(a,[(31,35+o,2.4),(33,39+o,1.6),(31,42+o,1.2)],fr)
        tube(a,[(30,32+o,4.6),(24,33+o,5.2),(19,34+o,4.8)],r)
        for x0 in(18,25): tube(a,[(x0,37+o,2.3),(x0,41+o,1.6),(x0-1,43+o,1.3)],r); [px(a,x0-3+2*i,45+o,R['cream'][4]) for i in range(3)]
        for i in range(3): fill(a,15+i//2,34+o+i*2,19-i//2,34+o+i*2,mem[4 if i%2 else 3]); fill(a,15+i//2,35+o+i*2,19-i//2,35+o+i*2,mem[2])
        cloth(a,[(23,29+o),(33,29+o),(34,35+o),(28,38+o),(23,36+o)],tk,tr)
        rider_oder_cut(a,rider)
        tube(a,[(18,32+o,3.8),(15,28+y,3.6),(14,28+y,3.5)],r)
        for sg,x0 in((-1,11),(1,17)):
            for i in range(5): fill(a,x0+sg*(i//2),26+y-i,x0+sg*(i//2)+(1 if i<3 else 0),26+y-i,R['cream'][4 if i<3 else 2])
        tube(a,[(14,28+y,3.7),(12,32+y,3),(11,36+y,2.2)],r); line(a,13,27+y,11,34+y,r[5])
        fill(a,10,30+y,11,30+y,R['fire'][4]); fill(a,15,30+y,16,30+y,R['fire'][4]); px(a,10,31+y,r[0]); px(a,16,31+y,r[0]); px(a,9,37+y,r[0]); px(a,12,37+y,r[0])
        wings(a,(30,29),k,1,r,0,.82,o,mem); return a
    if fly: wings(a,(18,30),k,-1,far(wr),5.5,.76,o)
    # tail and hindquarters
    if kin: [tube(a,[(32,31+o,1.6),(36,(31+y_)/2+o,1.5),(x,y_+o+(f+i)%2,1.1)],R['kinshif'] if i!=1 else r) for i,(x,y_) in enumerate(((38,27),(39,32),(37,38)))]
    elif m=='griffon': t=f%2; tube(a,[(32,31+o,1.3),(37,33+o,1.1),(39,30+o+t,1.1)],r); tube(a,[(39,29+o+t,1.7),(40,26+o+t,1.1)],R['hbrown'])
    else: sw=[0,1,2,1][f]*.5; tube(a,[(33,30+o,1.7),(36,32+o,2),(36.5+sw,36+o,1.8),(36+sw*2,39+o,1)],mane)
    e=o-1 if fly else 0; lift_leg=lambda v:2 if wk and not fly and v<0 else 0
    if not kin:
        tube(a,[(32,34+o,2.2),(33-st*.5,38+o,1.5),(32-st,40+e,1.4)],fr); fill(a,int(32-st)-1,41+e,int(32-st)+1,42+e,far(hoof)[2])
        tube(a,[(28,35+o,2.5),(28+st*.5,39+o,1.6),(28+st,42+e,1.5)],r); fill(a,28+st-2,43+e,28+st+1,44+e,hoof[1])
    tube(a,[(30,31+o,4.7),(25,32+o,4.8),(20,33+o,5.1)],r)
    for x0,sg in((16,1),(22,-1)):
        b_=-1 if x0==22 else 0; u=lift_leg(st*sg)
        if fly and x0==16: tube(a,[(16,37+o,2.2),(14,40+o,1.6),(15,42+o,1.4)],r); fill(a,14,42+o,16,43+o,hoof[2 if m!='griffon' else 3]); continue
        X=int(x0-st*sg*.5); tube(a,[(x0,37+o,2.3),(x0,40+o-u*.5,1.6),(X,42+b_-u+e*fly,1.5)],r); fill(a,X-2,43+b_-u+e*fly,X+1,44+b_-u+e*fly,hoof[1 if m!='griffon' else 3]); px(a,X-2,43+b_-u+e*fly,hoof[3])
    cloth(a,[(28,28+o),(34,29+o),(34,35+o),(30,37+o),(28,36+o)],tk,tr)
    cloth(a,[(14,32+o),(25,32+o),(25,37+o),(19,40+o),(14,38+o)],tk,tr)
    if m=='griffon': tube(a,[(18,32+o,4.6),(16,28+y,4.4)],HK); [px(a,14+i*2,34+o+(i%2),HK[2]) for i in range(4)]
    rider_oder_cut(a,rider)
    if m=='griffon':
        w=HK
        for x,yy in((20,21),(21,25)): poly(a,[(16,yy+y-2),(x+2,yy+y-1),(16,yy+y+4)],lambda X,Y:w[3 if Y<yy+y+1 else 2],w[0])
        tube(a,[(16,27+y,4.4),(15,24+y,4.4)],w); [px(a,13+i*2,30+y+(i%2),w[2]) for i in range(4)]
        fill(a,12,20+y,16,20+y,w[5]); g=R['ochre']; b=np.zeros_like(a)
        for yy,(x0,x1) in enumerate(((11,14),(10,14),(9,14),(9,13),(9,11),(9,10),(10,10))):
            for x in range(x0,x1+1): px(b,x,24+y+yy,g[5 if yy<2 and x<13 else 4 if yy<3 and x<14 else 3 if x<12 else 2])
        px(b,11,26+y,g[1]); fill(b,11,27+y,12,27+y,g[1]); lay(a,b,g[0])
        for x in(10,16): fill(a,x,22+y,x+1,23+y,OUT); px(a,x,23+y,R['fire'][4])
        fill(a,10,21+y,11,21+y,w[2]); fill(a,15,21+y,18,21+y,w[2])
        if kin: [poly(a,[(12+i*2,20+y),(15+i*2,20+y),(15+i*2,15+y+i)],lambda X,Y:R['kinshif'][3],R['kinshif'][0]) for i in range(3)]
    else:
        tube(a,[(18,32+o,4.2),(16,27+y,3.6)],r); tube(a,[(18,20+y,1.5),(19,24+y,1.9),(20,29+o,1.7)],mane)
        for x in(12,17): fill(a,x,17+y,x+1,20+y,r[4 if x<14 else 2]); px(a,x+(x>14),16+y,r[4 if x<14 else 2])
        tube(a,[(15.4,22+y,3.5),(13.6,27+y,2.8),(12,31+y,2.4)],r)
        fill(a,14,18+y,16,19+y,mane[3]); fill(a,14,20+y,15,21+y,mane[2]); line(a,13,23+y,11,29+y,R['white'][4] if m=='horse' else r[5])
        fill(a,11,23+y,11,24+y,OUT); fill(a,16,24+y,16,25+y,OUT); px(a,17,24+y,R['white'][5]); px(a,10,32+y,r[0]); px(a,13,33+y,r[0])
        line(a,10,28+y,14,29+y,tk[3]); line(a,14,29+y,18,24+y,tk[2]); px(a,14,29+y,tr[4]); px(a,10,28+y,tr[4])
    if ONLY is None: lance_q(a,s,cx,sy+o,nod)
    if fly: wings(a,(30,30),k,1,wr,8.5,.9,o)
    return a
def quad(s,d,anim,f,size=48):
    a=np.zeros((48,48,4),np.uint8); kin,m,r,fr,HK,mane,tk,tr,wr=_colors(s); wk=anim=='w'; fly=m!='horse'; hoof=R['dark'] if m!='griffon' else R['ochre']; k=FLAP[f]
    o,nod=hover(s,anim,f); y=o+nod; up=d=='u'; st=[1,0,-1,0][f] if wk and not fly else 0; gy=43 if not fly else 42+o; mem=R['membran']; rider=lambda:rider_front(a,s,d,10+o+nod)
    if fly:
        for sg,x in((-1,20),(1,27)): wings(a,(x,31),k,sg,r if m=='wyvern' else wr,8,.84 if m!='wyvern' else .84,o,mem if m=='wyvern' else None,True)
    if not up: rider_oder_cut(a,rider)
    for i,x in enumerate((21,27)):
        u=2 if (st==1 and i==0) or (st==-1 and i==1) else 0
        tube(a,[(x,36+o,2.5),(x,40+o,1.7),(x,gy-u,1.5)],r); fill(a,x-2,gy-u,x+1,gy+1-u,hoof[2] if m!='wyvern' else R['cream'][3])
    tube(a,[(24,32+o,5.4),(24,35+o,5.2)],r)
    if up:
        cloth(a,[(18,29+o),(31,29+o),(32,37+o),(24,39+o),(17,37+o)],tk,tr)
        if m=='wyvern': tube(a,[(24,33+o,2.4),(25+(f%2),39+o,1.7),(27,43+o,.9)],r)
        elif kin: [tube(a,[(24,33+o,1.8),(24+x*.6,38+o,1.5),(24+x+(f%2),43+o,1.1)],R['kinshif'] if x else r) for x in(-5,5,0)]
        elif m=='griffon': tube(a,[(24,33+o,1.2),(25,38+o,1.1)],r); tube(a,[(25+(f%2),39+o,1.8),(26,42+o,1.1)],R['hbrown'])
        else: tube(a,[(24,31+o,1.9),(24,36+o,2.2),(24+(f%2),41+o,1.1)],mane)
        rider_oder_cut(a,rider); return a
    cloth(a,[(18,32+o),(31,32+o),(32,38+o),(24,40+o),(17,38+o)],tk,tr)
    if m=='griffon':
        w=HK; tube(a,[(24,33+o,4.8),(24,29+y,4.3)],w); poly(a,[(22,30+y),(27,30+y),(27,33+y),(25,37+y),(22,33+y)],lambda x,yy:R['ochre'][5 if x<24 else 4 if yy<33+y else 2],R['ochre'][0])
        for x in(20,27): fill(a,x,28+y,x+1,29+y,OUT); px(a,x,28+y,R['fire'][4])
        fill(a,22,25+y,25,25+y,w[5]); fill(a,19,27+y,21,27+y,w[2]); fill(a,27,27+y,29,27+y,w[2])
        if kin: [poly(a,[(x-1,25+y),(x+2,25+y),(x+(x-24)*.5,20+y+abs(x-24)//2)],lambda X,Y:R['kinshif'][3],R['kinshif'][0]) for x in(21,24,27)]
    elif m=='wyvern':
        for sg in(-1,1):
            for i in range(5): X=24+sg*(3+i//2); fill(a,min(X,X+sg*(i<3)),27+y-i,max(X,X+sg*(i<3)),27+y-i,R['cream'][4 if i<3 else 2])
        tube(a,[(24,30+y,3.8),(24,34+y,3),(24,38+y,2.2)],r)
        for x in(21,26): fill(a,x,31+y,x+1,31+y,R['fire'][4])
        px(a,23,39+y,r[0]);px(a,25,39+y,r[0]); fill(a,24,29+y,24,35+y,r[5])
    else:
        tube(a,[(24,33+o,4),(24,29+y,3.4)],r); tube(a,[(24,27+y,3.3),(24,32+y,2.6),(24,36+y,2.3)],r)
        for x in(21,27): fill(a,x-1,21+y,x,24+y,r[4 if x<24 else 2])
        fill(a,23,22+y,25,25+y,mane[3]); fill(a,24,25+y,24,27+y,mane[2]); fill(a,24,28+y,24,33+y,R['white'][4])
        for x in(21,27): fill(a,x,27+y,x,28+y,OUT)
        px(a,23,37+y,r[0]);px(a,25,37+y,r[0]); fill(a,22,32+y,26,32+y,tk[3]); px(a,22,32+y,tr[4]);px(a,26,32+y,tr[4])
    return a
