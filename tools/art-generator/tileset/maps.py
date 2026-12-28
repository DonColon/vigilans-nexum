from atlas import *
LAY=['ground','details','objects1','objects2','objects3','objects4']
class Map:
    def __init__(s,name,w,h,base,title,tint=None,lights=(),var=None):
        s.name,s.w,s.h,s.title,s.tint=name,w,h,title,tint; s.lights=list(lights); s.g=rng('map',name); s.wiki=None; s.flicker=[0]*len(s.lights)
        s.L={l:[-1]*(w*h) for l in LAY}; s.auto=[]
        for y in range(h):
            for x in range(w): s.L['ground'][y*w+x]=idx(s.pick(base))
    def pick(s,b): return b if isinstance(b,str) else s.g.choice(b)
    def inb(s,x,y): return 0<=x<s.w and 0<=y<s.h
    def ground(s,x0,y0,x1,y1,b):
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                if s.inb(x,y): s.L['ground'][y*s.w+x]=idx(s.pick(b))
    def cells(s,*rects):
        c=set()
        for r in rects:
            x0,y0,x1,y1=r
            c|={(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)}
        return c
    def put(s,cell,i,layer=None):
        x,y=cell
        if not s.inb(x,y): return
        k=y*s.w+x
        if layer: s.L[layer][k]=i; return
        top=max([n for n,l in enumerate(LAY) if s.L[l][k]>=0]); s.L[LAY[min(len(LAY)-1,top+1)]][k]=i
    def autot(s,name,cells,layer=None,border=True,link=()):
        """link: neighbouring cells it joins without an edge (bridge, shore)"""
        cells=set(cells); link=set(link)
        for (x,y) in cells:
            m=0
            for b,dx,dy in((N,0,-1),(NE,1,-1),(E_,1,0),(SE,1,1),(S,0,1),(SW,-1,1),(W_,-1,0),(NW,-1,-1)):
                if (x+dx,y+dy) in cells or (x+dx,y+dy) in link or (border and not s.inb(x+dx,y+dy)): m|=b
            s.put((x,y),idx(AUTO[name][canon(m)]),layer)
    def lin(s,name,cells):
        cells=set(cells)
        for (x,y) in cells:
            m=sum(b for b,dx,dy in((1,0,-1),(2,1,0),(4,0,1),(8,-1,0)) if (x+dx,y+dy) in cells); s.put((x,y),idx(f'{name}_{m}'))
    def obj(s,n,x,y):
        """x,y = upper left cell"""
        n=s.pick(n); _,_,w,h=POS[n]
        lv=0
        for j in range(h):
            for i in range(w):
                if s.inb(x+i,y+j): k=(y+j)*s.w+x+i; lv=max(lv,max(q for q,l in enumerate(LAY) if s.L[l][k]>=0))
        l=LAY[min(len(LAY)-1,lv+1)]
        im=REG[NAMES[n]]['img']
        for j in range(h):
            for i in range(w):
                if s.inb(x+i,y+j) and im[j*T:(j+1)*T,i*T:(i+1)*T,3].any(): s.L[l][(y+j)*s.w+x+i]=idx(n,i,j)
    def tree(s,n,x,y): n=s.pick(n); _,_,w,h=POS[n]; s.obj(n,x-(w-1)//2,y-h+1)
    def light(s,x,y,r=3.2,c=(255,196,110),p=.55,flicker=0): s.lights.append((x+.5,y+.5,r,c,p)); s.flicker.append(flicker)
    def lighting(s):
        """The light as data, for the map's JSON; None when the map is seen as it is painted"""
        if not s.lights and (not s.tint or tuple(s.tint)==(255,255,255)): return None
        hx=lambda c:'#%02x%02x%02x'%tuple(c)
        return dict(ambient=hx(s.tint or (255,255,255)),lights=[dict(column=round(x-.5,3),row=round(y-.5,3),radius=r,color=hx(c),strength=p,**({'flicker':f} if f else {})) for (x,y,r,c,p),f in zip(s.lights,s.flicker)])
    def house(s,st,x,y,w,rr=2,fl=2,door=None,win=None,arc=(),lit=(),fx=()):
        """y = topmost roof row; then fl wall rows"""
        for j in range(rr):
            rn='t' if j==0 else 'b' if j==rr-1 else 'm'
            for i in range(w): s.put((x+i,y+j),idx(f'{st}_roof_{rn}{"l" if i==0 else "r" if i==w-1 else "m"}'))
        for f in range(fl):
            low=f==fl-1; yy=y+rr+f
            for i in range(w):
                e='l' if i==0 else 'r' if i==w-1 else 'm'; n=f'{st}_wall_{"lower" if low else "upper"}_{e}'
                if not low and min(i,w-1-i)%2==1: n=f'{st}_window_upper' + ('_lit' if (i,f) in lit or lit=='all' and s.g.random()<.7 else '')
                if not low and w<=3 and i==1: n=f'{st}_window_flowers' if st in('bellum','thysia') else f'{st}_window_upper'
                if low:
                    if door is not None and i==door: n=f'{st}_doorway'
                    elif i in arc: n=f'{st}_arcade'
                    elif 0<i<w-1 and door is not None and abs(i-door)>1 and not arc: n=f'{st}_window_lower'
                s.put((x+i,yy),idx(n))
        for (n,i,j) in fx: s.obj(n if n in NAMES else f'{st}_{n}',x+i,y+j)
        for i in range(w): 
            if s.inb(x+i,y+rr+fl) : s.put((x+i,y+rr+fl),idx('shadows_s'),None)
    def compose(s,f=0,light=True):
        c=np.zeros((s.h*T,s.w*T,4),np.uint8)
        for l in LAY:
            for k,i in enumerate(s.L[l]):
                if i>=0:
                    i=ANI.get(i,[i]*4)[f%4] ; x,y=i%COLS,i//COLS; over(c,ATLAS[y*T:y*T+T,x*T:x*T+T],(k%s.w)*T,(k//s.w)*T)
        return c
    def lightmap(s):
        """The light for the previews. The game computes the same from lighting(): src/game/lighting/rules/LightMap.ts"""
        hh,ww=s.h*T,s.w*T; m=np.ones((hh,ww,3),float)*(np.array(s.tint)/255 if s.tint else 1)
        yy,xx=np.mgrid[0:hh,0:ww]
        for (x,y,r,c,p) in s.lights:
            d=np.hypot((xx//2*2)-x*T,((yy//2*2)-y*T)*1.15)/(r*T); q=np.clip(1-d,0,1); z=q*7; fr=z-np.floor(z); q=(np.floor(z)+np.where(((xx//2+yy//2)%2)==0,fr>.42,fr>.72))/7
            m+=(q*p)[...,None]*(np.array(c)/255)
        return np.clip(m,0,1.35)
    def lit(s,f=0,extra=None):
        c=s.compose(f); 
        if extra: extra(c)
        r=c[...,:3].astype(float)*s.lightmap(); c[...,:3]=np.clip(r,0,255); return c
ANI={}
for r in REG:
    if '~' in r['name']:
        b,f=r['name'].split('~'); x,y,w,h=POS[b]
        for j in range(h):
            for i in range(w): ANI.setdefault(idx(b,i,j),[idx(b,i,j)]*4)[int(f)]=idx(r['name'],i,j)
for k,v in ANI.items():
    if v[2]==k and v[3]==k and v[1]!=k: v[2],v[3]=k,v[1]
