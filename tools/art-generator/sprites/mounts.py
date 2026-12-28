"""Mounted units, 48x48. Compact three-quarter view: the mount visibly carries,
the rider sits large in the saddle, weapon diagonal, blanket in the team colour, far legs shaded violet."""
def far(r): return [tuple(int(c*.55+p*.45) for c,p in zip(x,H('3a3052'))) for x in r]
def lay(a,b,ol):
    """Lays a part on top; where it covers others, a line in its own colour separates them"""
    m=b[...,3]>0; n=np.zeros_like(m); n[1:]|=m[:-1]; n[:-1]|=m[1:]; n[:,1:]|=m[:,:-1]; n[:,:-1]|=m[:,1:]
    ring=n&~m&(a[...,3]>200); a[ring]=(*ol,255); over(a,b)
def tube(a,pts,r,key=0,lo=0,hi=5,spec=True):
    """soft body shape of circles along a line, lit from the upper left, hard steps"""
    h,w=a.shape[:2]; z=np.full((h,w),-9.); v=np.zeros((h,w)); P=[]
    for (x0,y0,r0),(x1,y1,r1) in zip(pts,pts[1:]):
        n=max(2,int(math.hypot(x1-x0,y1-y0)*2))
        for i in range(n+1): t=i/n; P.append((x0+(x1-x0)*t,y0+(y1-y0)*t,r0+(r1-r0)*t))
    for cx,cy,rd in P:
        for y in range(max(0,int(cy-rd)),min(h,int(cy+rd)+2)):
            for x in range(max(0,int(cx-rd)),min(w,int(cx+rd)+2)):
                dx,dy=(x-cx)/(rd+.01),(y-cy)/(rd+.01); q=dx*dx+dy*dy
                if q<=1:
                    nz=math.sqrt(1-q)
                    if nz*rd>z[y,x]: z[y,x]=nz*rd; v[y,x]=-dx*.45-dy*.65+nz*.35
    b=np.zeros_like(a)
    for y in range(h):
        for x in range(w):
            if z[y,x]>-9:
                q=v[y,x]; c=1 if q<-.3 else 2 if q<.08 else 3 if q<.62 else 4 if q<.86 or not spec else 5
                px(b,x,y,r[max(lo,min(hi,c))])
    lay(a,b,r[0]); return a
def poly(a,pts,fn,ol):
    b=np.zeros_like(a); h,w=a.shape[:2]
    for y in range(h):
        for x in range(w):
            ins=False; j=len(pts)-1
            for i in range(len(pts)):
                xi,yi=pts[i];xj,yj=pts[j]
                if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/(yj-yi)+xi: ins=not ins
                j=i
            if ins: px(b,x,y,fn(x,y))
    lay(a,b,ol); return a
def cloth(a,pts,r,trim):
    """saddle blanket with a trim along its lower edge"""
    b=np.zeros_like(a); x0=min(p[0] for p in pts); x1=max(p[0] for p in pts)
    poly(b,pts,lambda x,y:r[4 if x<x0+(x1-x0)*.3 else 3 if x<x0+(x1-x0)*.72 else 2],r[0])
    m=b[...,3]>0
    for x in range(48):
        ys=np.where(m[:,x])[0]
        if len(ys): px(b,x,ys[-1],trim[4 if x<(x0+x1)/2 else 2])
    lay(a,b,r[0])
def mix_(p,q,t): return p+(q-p)*t
def wing_feather(a,root,tip,wid,r,side=1):
    """blade-shaped wing: bright leading edge, flight feathers along the trailing edge"""
    rx,ry=root;tx,ty=tip; L=math.hypot(tx-rx,ty-ry); ux,uy=(tx-rx)/L,(ty-ry)/L; nx,ny=-uy,ux
    if ny<0: nx,ny=-nx,-ny
    b=np.zeros_like(a)
    for y in range(48):
        for x in range(48):
            t=((x-rx)*ux+(y-ry)*uy)/L; n=(x-rx)*nx+(y-ry)*ny+3.2*math.sin(max(0,min(1,t))*math.pi)*1.0
            if -.04<=t<=1:
                k=(t*5)%1; mx=wid*(1-max(0,t)**2.2)*(.62+.38*math.sin(min(1,t*1.5+.25)*math.pi/2))+1.2-(1.6*k if t>.2 else 0)
                if 0<=n<=mx: 
                    c=5 if n<1.3 else 4 if n<mx*.45 else 3 if n<mx*.75 else 2
                    if n>mx*.42 and k<.17 and t>.15: c=1
                    px(b,x,y,r[c])
    lay(a,b,r[0])
def wing_bat(a,root,wrist,tip,ends,bone,mem):
    """dragon wing: bones in front, bright membrane with a notched edge"""
    pts=[root,wrist,tip]; prev=tip
    for e in ends: 
        mx,my=(prev[0]+e[0])/2,(prev[1]+e[1])/2; mx+=(wrist[0]-mx)*.22; my+=(wrist[1]-my)*.22; pts+=[(mx,my),e]; prev=e
    ln=max(8,math.hypot(tip[0]-root[0],tip[1]-root[1]))
    poly(a,pts,lambda x,y: mem[4 if math.hypot(x-wrist[0],y-wrist[1])<ln*.34 else 3 if math.hypot(x-wrist[0],y-wrist[1])<ln*.66 else 2],bone[0])
    for e in ends[:-1]: line(a,int(wrist[0]),int(wrist[1]),int(e[0]),int(e[1]),bone[2])
    tube(a,[(*root,1.5),(*wrist,1.3),(*tip,.7)],bone,hi=4)
def arm_weapon(a,s,hx,hy):
    k=s['w']; sv=R['silver']; w=R['wood']; b=np.zeros_like(a)
    if k=='lance':
        for i in range(-13,14): x,y=hx-i*.86,hy-i*.86; px(b,int(x),int(y),w[5 if i%5 else 3]); px(b,int(x)+1,int(y),w[2])
        X,Y=int(hx-14*.86),int(hy-14*.86)
        for i,(p,q) in enumerate(((-3,2),(-1,3),(0,3),(1,3),(2,3))): 
            for j in range(p,q): px(b,X-4+i+j-0,Y-4+i-0,sv[5 if j<0 else 4 if j<1 else 2])
    elif k in('sword','blade','greatsword'):
        for i in range(2,14): x,y=hx-i*.12,hy-i; px(b,int(x),int(y),sv[5]);px(b,int(x)+1,int(y),sv[3]); 
        fill(b,hx-3,hy-1,hx+1,hy-1,R['ochre'][4]); px(b,hx+1,hy+1,w[3])
    elif k=='axe':
        for i in range(-4,13): px(b,int(hx-i*.8),int(hy-i*.7),w[4]); px(b,int(hx-i*.8),int(hy-i*.7)+1,w[2])
        X,Y=int(hx-10*.8),int(hy-10*.7)
        for y in range(-5,7):
            wd=5-abs(y-1)//2
            for x in range(wd): px(b,X-3-x+abs(y-1)//4,Y+y,sv[5 if x>=wd-1 else 4 if y<0 else 3 if y<3 else 2])
        fill(b,X-2,Y-1,X,Y+2,R['iron'][2])
    outline(b,OUT); over(a,b)
def rider_side(a,s,cx,sy,nod=0):
    """rider in the saddle, looking left. sy = height of the saddle"""
    ar=R[s['arm'] or s['top']]; top=R[s['top']]; pd=R[s['pads'] or s['top']]; sk=R[s['skin']]; pt=R[s['pants']]; bt=R[s['boots']]; ty=sy-10+nod
    if s['cape']: tube(a,[(cx+3,ty+2,3),(cx+6,sy+2,3.4),(cx+9,sy+5,2.6)],R[s['cape']])
    tube(a,[(cx-4,ty+4,1.6),(cx-7,ty+7,1.5)],far(ar))                       # far arm
    tube(a,[(cx+1,sy-1,3.3),(cx,ty+3,4.0)],ar)                              # torso
    fill(a,cx-3,sy-1,cx+4,sy-1,R[s['belt']][2])
    if s['arm']: px(a,cx-3,ty+4,ar[5]); px(a,cx-2,ty+4,ar[5]); px(a,cx-3,ty+5,ar[4])
    tube(a,[(cx+1,sy,2.7),(cx-4,sy+3,2.4)],pt); tube(a,[(cx-4,sy+3,2.0),(cx-3,sy+8,1.7),(cx-5,sy+9,1.2)],bt)  # leg, boot
    lg=s['hair'] in('long','wavy','curly') and s['head'] is None   # long hair falls over the shoulder
    if lg: tube(a,[(cx,ty+2,2.8),(cx+1,ty+3,2.6)],pd)
    # head
    b=np.zeros_like(a); hy=ty-9; hc=cx-1
    fill(b,hc-4,hy+3,hc+2,hy+8,sk[4]); fill(b,hc-3,hy+9,hc+1,hy+9,sk[3]); px(b,hc-5,hy+7,sk[4]); fill(b,hc-3,hy+5,hc-3,hy+6,OUT); px(b,hc-2,hy+5,R['white'][5]); fill(b,hc+1,hy+5,hc+1,hy+7,sk[2]); fill(b,hc-4,hy+3,hc+1,hy+3,sk[3])
    if s['beard']: fill(b,hc-3,hy+9,hc+1,hy+9,R[s['hc']][2])
    hairf(b,s,hc,hy,'l')
    if s['head']=='helm': fill(b,hc+3,hy+3,hc+5,hy+8,ar[2]); fill(b,hc-1,hy-2,hc+4,hy-1,top[3]); fill(b,hc+4,hy-1,hc+7,hy,top[2]); fill(b,hc-1,hy-2,hc+1,hy-2,top[4])
    lay(a,b,OUT)
    # near arm with the weapon
    hx,hy2=cx-7,ty+9
    arm_weapon(a,s,hx,hy2)
    tube(a,[(cx+2,ty+4,2.1),(cx-1,ty+8,1.9),(hx+1,hy2,1.7)],ar); fill(a,hx-1,hy2-1,hx+1,hy2+1,sk[4] if s['arm'] is None else ar[4]); px(a,hx+1,hy2+1,sk[2] if s['arm'] is None else ar[2])
    if not lg: tube(a,[(cx+2,ty+2,3.0),(cx+3,ty+3,2.6)],pd)
def rider_front(a,s,d,hy):
    """rider from the front/back; the legs disappear behind the mount"""
    w=s['w']; p=person(dict(s,w=None),d,'i',0,cx=24,foot=hy+25,mounted=True,size=48); p[hy+20:]=0; outline(p,OUT); over(a,p)
    b=np.zeros_like(a); sg=-1 if d=='d' else 1; hx=24+sg*8; y=hy+16
    if w=='lance':
        for i in range(-7,12): px(b,int(hx+sg*i*.35),y-i,R['wood'][5]); px(b,int(hx+sg*i*.35)+1,y-i,R['wood'][2])
        X=int(hx+sg*12*.35); [fill(b,X-(1 if 0<i<4 else 0),y-16+i,X+1,y-16+i,R['silver'][5 if i<3 else 3]) for i in range(5)]
    elif w=='axe':
        for i in range(-3,10): px(b,int(hx+sg*i*.4),y-i,R['wood'][4]); px(b,int(hx+sg*i*.4)+1,y-i,R['wood'][2])
        X=int(hx+sg*3.5); [fill(b,*(sorted((X+sg,X+sg*(5-abs(i)//2)))[:1]),y-9+i,sorted((X+sg,X+sg*(5-abs(i)//2)))[1],y-9+i,R['silver'][4 if i<1 else 3]) for i in range(-4,5)]
    else:
        for i in range(2,13): x=int(hx+sg*i*.45); px(b,x,y-i,R['silver'][5]); px(b,x+1,y-i,R['silver'][3])
        fill(b,hx-2,y-1,hx+2,y-1,R['ochre'][4])
    outline(b,OUT); over(a,b); fill(a,hx-1,y-1,hx+1,y+1,R[s['arm'] or s['skin']][4 if s['arm'] else 3])
FLAP=[0,1,2,1]
def quad(s,d,anim,f,size=48):
    a=np.zeros((48,48,4),np.uint8); kin=s['mount']=='kinshi'; m='griffon' if kin else s['mount']; r=R[s['mc']]; HK=R['kinshik'] if kin else R['white']; fr=far(r); mane=R[s.get('mane') or 'hdbrown']; tk=R[s.get('tack') or 'leather']; tr=R['ochre']; wk=anim=='w'
    fly=m!='horse'; hoof=R['dark'] if m!='griffon' else R['ochre']
    lift=(2+[0,-1,0,1][f]) if fly else ([0,1,0,1][f] if wk else 0); nod=0 if wk else [0,0,1,1][f]; o=-lift
    wr=R['wings'] if m=='pegasus' else R['kinshif'] if kin else R['hbrown']
    if d=='l':
        if m=='wyvern':
            k=[0,1,2,1][f]; mem=R['membran']
            W=[((27,24),(35,14),(46,4),[(45,14),(39,22),(29,28)]),((27,24),(37,19),(47,14),[(45,23),(38,28),(29,29)]),((27,25),(35,27),(46,41),[(40,42),(34,39),(28,33)])][k]
            sh=lambda p:(p[0],p[1]+o)
            FW=[((16,24),(10,14),(5,7),[(12,20),(18,26)]),((16,24),(9,18),(2,14),[(9,24),(18,27)]),((16,25),(11,30),(9,38),[(15,36),(19,30)])][k]
            wing_bat(a,sh(FW[0]),sh(FW[1]),sh(FW[2]),[sh(e) for e in FW[3]],fr,far(mem))
            tq=[0,1,1,0][f]
            tube(a,[(32,29+o,4.2),(38,33+o,2.8),(43,32+o+tq,1.8),(47,28+o+tq,.9)],r)
            tube(a,[(29,33+o,2.6),(33,37+o,1.7),(31,41+o,1.1)],fr); 
            tube(a,[(31,28+o,5.2),(24,27+o,6.3),(18,28+o,5.4)],r)
            for i in range(5): fill(a,18+i*3,33+o-(i>3),20+i*3,34+o-(i>3),mem[3 if i%2 else 4])
            tube(a,[(24,33+o,2.9),(27,38+o,1.9),(24,42+o,1.2)],r); 
            for x in(22,24,26): px(a,x,43+o,R['cream'][4])
            tube(a,[(18,27+o,4.8),(13,24+o+nod,4),(10,25+o+nod,3.4)],r)
            y=26+o+nod
            for i in range(6): fill(a,11+i,y-5-i//2,12+i,y-4-i//2,R['cream'][4 if i<4 else 2]); 
            tube(a,[(10,y,3.4),(7,y+4,2.7),(4,y+8,1.7)],r); line(a,4,y+10,9,y+5,r[0]); fill(a,8,y,9,y,R['fire'][4]); px(a,3,y+8,r[0]); px(a,7,y-1,r[5])
            for i in range(4): px(a,15+i*3,22+o+(i%2),r[5]); px(a,15+i*3,21+o+(i%2),r[4])
            cloth(a,[(20,23+o),(31,23+o),(32,31+o),(27,33+o),(21,31+o)],tk,tr)
            rider_side(a,s,25,24+o,nod)
            wing_bat(a,sh(W[0]),sh(W[1]),sh(W[2]),[sh(e) for e in W[3]],r,mem)
            return a
        tuck=fly
        if fly: 
            tp=[(4,6),(1,18),(6,38)][FLAP[f]]; wing_feather(a,(17,24+o),(tp[0],tp[1]+o),6,far(wr))
        st=[(3,-3),(1,-1),(-3,3),(-1,1)][f] if wk and not fly else (0,0)
        # tail
        if m=='griffon': tube(a,[(35,28+o,1.4),(40,32+o,1.2),(43,28+o+(f%2),1.2)],r); tube(a,[(43,27+o+(f%2),1.9),(44,24+o+(f%2),1.2)],R['hbrown'])
        else: sw=[0,1,2,1][f]; tube(a,[(35,26+o,2),(39,28+o,2.6),(40+sw//2,34+o,2.4),(39+sw,39+o,1.1)],mane)
        # far legs
        if tuck: tube(a,[(16,32+o,2.3),(11,35+o,1.7),(12,39+o,1.4)],fr); tube(a,[(31,33+o,2.8),(36,37+o,1.7),(38,41+o,1.3)],fr)
        else: tube(a,[(18,33,2.4),(16-st[0]*.6,38,1.7),(16-st[0],43,1.5)],fr); tube(a,[(30,33,2.7),(31-st[1]*.4,38,1.8),(29-st[1],43,1.5)],fr)
        # body
        tube(a,[(32,29+o,5.6),(25,29+o,5.4),(18,28+o,5.9)],r)
        # near legs
        if tuck: 
            tube(a,[(19,32+o,2.7),(16,37+o,1.9),(19,41+o,1.5)],r); fill(a,18,41+o,20,42+o,hoof[2]); tube(a,[(33,31+o,3.4),(34,37+o,2),(37,42+o,1.4)],r); fill(a,36,42+o,38,43+o,hoof[2] if m!='griffon' else r[2])
        else:
            for (x0,rr,s_) in((21,2.7,st[0]),(33,3.4,st[1])):
                u=1 if wk and s_<0 else 0
                tube(a,[(x0,32,rr),(x0+s_*.5+(1 if x0>30 else 0),37,1.9),(x0+s_,42-u,1.6)],r); fill(a,int(x0+s_)-2,42-u,int(x0+s_)+1,44-u,hoof[1]); px(a,int(x0+s_)-2,42-u,hoof[3])
        y=o+nod
        cloth(a,[(27,24+o),(37,26+o),(38,34+o),(33,36+o),(28,33+o)],tk,tr)
        if m=='griffon':
            W_=HK; tube(a,[(18,27+o,5.4),(14,21+y,4.7),(12,16+y,4.4)],W_)
            for i in range(4): px(a,13+i*2,28+o-(i%2),W_[1]); px(a,12+i*2,24+y+(i%2),W_[2])
            tube(a,[(11,15+y,4.3),(9,16+y,3.6)],W_)
            poly(a,[(7,14+y),(8,20+y),(5,21+y),(4,23+y),(2,20+y),(3,16+y)],lambda x,yy:R['ochre'][5 if yy<17+y else 4 if yy<19+y else 2],R['ochre'][0])
            fill(a,8,14+y,9,15+y,OUT); px(a,8,14+y,R['fire'][4]); fill(a,7,12+y,10,12+y,W_[2]); fill(a,14,9+y,15,12+y,W_[4]); fill(a,16,10+y,16,12+y,W_[2])
        else:
            tube(a,[(18,27+o,5.2),(14,21+y,4.3),(12,16+y,3.6)],r)
            tube(a,[(17,11+y,1.4),(18,17+y,2.1),(21,23+o,2.0)],mane)
            tube(a,[(12,15+y,3.9),(8,19+y,3.0),(5,23+y,2.4)],r)
            fill(a,13,8+y,14,11+y,r[4]); px(a,13,7+y,r[4]); fill(a,15,9+y,15,11+y,r[1]); fill(a,11,11+y,13,12+y,mane[3]); px(a,10,13+y,mane[3])
            fill(a,9,16+y,9,17+y,OUT); px(a,10,16+y,R['white'][5]); px(a,4,23+y,r[0]); 
            line(a,6,18+y,9,23+y,tk[3]); line(a,9,20+y,14,15+y,tk[3]); px(a,8,21+y,tr[4]); line(a,9,23+y,19,24+o,tk[2])
        # chest blanket
        cloth(a,[(12,26+o),(20,25+o),(22,33+o),(17,37+o),(11,33+o)],tk,tr)
        rider_side(a,s,26,24+o,nod)
        if fly:
            tp=[(46,5),(47,20),(44,41)][FLAP[f]]; wing_feather(a,(26,26+o),(tp[0],tp[1]+(o if FLAP[f]<2 else 0)),9,wr)
        return a
    # front and back view
    up=d=='u'; k=FLAP[f]
    if fly:
        for sg in(-1,1):
            if m=='wyvern':
                mem=R['membran']; Wd=[((5,20),(13,8),(22,2),[(21,14),(14,22),(4,26)]),((5,20),(14,14),(23,14),[(20,24),(13,27),(4,27)]),((5,22),(14,23),(22,37),[(16,36),(10,33),(4,28)])][k]
                q=lambda p:(24+sg*p[0],p[1]+o+2); wing_bat(a,q(Wd[0]),q(Wd[1]),q(Wd[2]),[q(e) for e in Wd[3]],r,mem)
            else:
                tp=[(22,6),(23,19),(20,37)][k]; wing_feather(a,(24+sg*4,25+o),(24+sg*tp[0],tp[1]+o),7,wr)
    st=[1,0,-1,0][f] if wk and not fly else 0; gy=43 if not fly else 41+o
    if not up: rider_oder_cut(a,lambda:rider_front(a,s,d,4+o+nod))
    for i,x in enumerate((20,28)):
        u=2 if (st==1 and i==0) or (st==-1 and i==1) else 0
        tube(a,[(x,33+o,2.8),(x,38+o,1.9),(x,gy-u,1.6)],r); fill(a,x-2,gy-u,x+1,gy+1-u,hoof[2] if m!='wyvern' else R['cream'][3])
    tube(a,[(24,27+o,6.2),(24,32+o,6.0)],r)
    if up:
        cloth(a,[(18,24+o),(31,24+o),(33,35+o),(24,38+o),(16,35+o)],tk,tr)
        if m=='wyvern': tube(a,[(24,29+o,2.8),(25+(f%2),36+o,2),(28,42+o,1)],r)
        elif kin: [tube(a,[(24,29+o,2),(24+x*.6,36+o,1.7),(24+x+(f%2),43+o,1.2)],R['kinshif'] if x else r) for x in(-6,6,0)]
        elif m=='griffon': tube(a,[(24,29+o,1.3),(25,36+o,1.2)],r); tube(a,[(25+(f%2),37+o,2),(26,40+o,1.2)],R['hbrown'])
        else: tube(a,[(24,27+o,2.2),(24,33+o,2.6),(24+(f%2),40+o,1.2)],mane)
        rider_oder_cut(a,lambda:rider_front(a,s,d,4+o+nod)); return a
    y=o+nod
    cloth(a,[(18,28+o),(31,28+o),(33,36+o),(24,39+o),(16,36+o)],tk,tr)
    if m=='griffon':
        W_=HK; tube(a,[(24,29+o,5.6),(24,25+y,4.8)],W_); tube(a,[(24,24+y,4.8),(24,25+y,4.6)],W_); poly(a,[(22,25+y),(27,25+y),(27,29+y),(25,33+y),(22,29+y)],lambda x,yy:R['ochre'][5 if x<24 else 4 if yy<29+y else 2],R['ochre'][0])
        for x in(20,27): fill(a,x,23+y,x+1,24+y,OUT); px(a,x,23+y,R['fire'][4])
        fill(a,22,18+y,25,18+y,W_[5]); fill(a,19,22+y,21,22+y,W_[2]); fill(a,27,22+y,29,22+y,W_[2])
    elif m=='wyvern':
        for sg in(-1,1): 
            for i in range(6): fill(a,24+sg*(3+i//2)-(sg<0),20+y-i,24+sg*(3+i//2)+(sg>0),20+y-i,R['cream'][4 if i<4 else 2])
        tube(a,[(24,23+y,4.2),(24,29+y,3.3),(24,34+y,2.3)],r)
        for x in(21,26): fill(a,x,25+y,x+1,25+y,R['fire'][4])
        px(a,23,35+y,r[0]);px(a,25,35+y,r[0]); fill(a,24,22+y,24,30+y,r[5])
    else:
        tube(a,[(24,28+o,4.6),(24,23+y,3.8)],r); tube(a,[(24,21+y,3.7),(24,27+y,2.9),(24,32+y,2.5)],r)
        for x in(21,27): fill(a,x-1,15+y,x,18+y,r[4 if x<24 else 2])
        fill(a,23,16+y,25,20+y,mane[3]); fill(a,24,20+y,24,22+y,mane[2]); fill(a,24,23+y,24,29+y,R['white'][4])
        for x in(21,27): fill(a,x,22+y,x,23+y,OUT)
        px(a,22,33+y,r[0]);px(a,26,33+y,r[0]); fill(a,21,28+y,27,28+y,tk[3]); px(a,21,28+y,tr[4]);px(a,27,28+y,tr[4])
    return a
R['wings']=ramp('66708c 8d98b2 b6c0d0 d5dce3 ebeff0 fbfcfa'); R['membran']=ramp('4a2b2c 7a4539 a3644a c4865f dba87e efcba3')

R['kinshik']=ramp('7d6a63 a8928a cfc0b5 e8ddd0 f5efe4 fffdf8'); R['kinshif']=ramp('3a1a22 662a30 96403c bd5f4b d98a69 efbb95'); R['kinshi']=ramp('6b4a44 9a7263 c49c84 dfc2a6 efdcc3 faf0df')
