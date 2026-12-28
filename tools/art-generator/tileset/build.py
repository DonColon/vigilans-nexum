from tiles import *
from tiles import REG,NAMES,AUTO
g='house'
R['limewash']=ramp('6f7d9c a3adc2 d3d8e0 eceef0 f8f8f5 ffffff')   # limewashed white, cool shadows
R['sandtrim']=ramp('6a4f48 8f7160 b39478 cdb193 dfc9ad eedfc8')
def frame(a,x0,y0,x1,y1,c):
    fill(a,x0,y0,x1,y0,c);fill(a,x0,y1,x1,y1,c);fill(a,x0,y0,x0,y1,c);fill(a,x1,y0,x1,y1,c)
def wallbase(kind,r,key,w=1,h=1):
    q=rng('wb',key)
    if kind=='plaster':
        a=new(w,h); a[...,:3]=r[3]; a[...,3]=255
        for i in range(10*w*h):
            x,y=q.randrange(w*T),q.randrange(h*T); c=r[4 if i%3 else 2]
            for k in range(q.choice((2,3,5))): px(a,min(w*T-1,x+k),y,c)
        return a
    if kind=='brick': return bricks(r,key,w,h,3 if r is not R['dark'] else 2,8,6)
    if kind=='block': return bricks(r,key,w,h,3,12,8,.25)
    if kind=='timber':
        a=wallbase('plaster',r,key,w,h); return a
    if kind=='wood':
        a=np.concatenate([planks(R['plank'],(key,i),2,True) for i in range(w)],1); return np.concatenate([a]*h,0)
    if kind=='rock':
        return bricks(r,key,w,h,3,24,12,.2)
ST={
 # roof, wall, trim colour, shop colour, roof kind, wall kind, window shape
 'bellum':dict(roof='terra',wall='plaster',trim='cobble',sh='green',rk='tile',wk='plaster',win='arch',flag=('terra','ochre'),gw='cobble'),
 'bellumalt':dict(roof='terra',wall='cream',trim='wood',sh='wood',rk='tile',wk='timber',win='sq',flag=('ochre','red'),gw='stone'),
 'adolla':dict(roof='slate',wall='stone',trim='wood',sh='blue',rk='slate',wk='block',win='sq',flag=('blue','ochre'),gw='stone'),
 'village':dict(roof='thatch',wall='plank',trim='wood',sh='wood',rk='thatch',wk='wood',win='sq',flag=('green','cream'),gw='wood'),
 'thysia':dict(roof='limewash',wall='limewash',trim='sandtrim',sh='blue',rk='flat',wk='plaster',win='sq',flag=('blue','cream'),gw='sandtrim'),
 'vaestrall':dict(roof='black',wall='cold',trim='black',sh='black',rk='slate',wk='block',win='tall',flag=('black','ochre'),gw='cold'),
 'fortress':dict(roof='dark',wall='dark',trim='dark',sh='iron',rk='slate',wk='brick',win='slit',flag=('stone','black'),gw='dark'),
 'alvorath':dict(roof='cream',wall='cream',trim='glow',sh='glow',rk='flat',wk='rock',win='tall',flag=('cream','ochre'),gw='cream'),
 'ruin':dict(roof='ash',wall='ash',trim='wood',sh='ash',rk='tile',wk='brick',win='broken',flag=('ash','red'),gw='ash'),
}
def rooftex(kind,r,key,row):
    a=new(); a[...,3]=255; q=rng('rf',key,row)
    for y in range(T):
        for x in range(T):
            if kind=='tile':
                u=x%4; k=y%6; c=[4,3,3,1][u]
                if k==5: c=max(0,c-2)
                elif k==0: c=min(5,c+(1 if u<2 else 0))
                if (x//4*5+y//6*3+row)%11==0: c=max(1,c-1)
            elif kind=='slate':
                k=y%5; o=(y//5%2)*3; u=(x+o)%6; c=3
                if k==4 or u==5: c=1
                elif k==0: c=4
                elif ((x+o)//6*7+y//5*3+row)%5==0: c=2
            elif kind=='thatch':
                c=3 if (x*5+y//5*3)%7<4 else 2
                if (x*3+y)%11==0: c=4
                if y%8==7: c=1 if x%3 else 2
                if y%8==0: c=4
            a[y,x,:3]=r[c]
    return a
def flatroof(r,row,col):
    a=slabs(r,('fr',row,col),4 if r is not R['limewash'] else 2,12)
    if row==0: fill(a,0,0,23,5,r[5]); fill(a,0,5,23,6,r[1]); fill(a,0,7,23,8,r[3])
    if row==2: fill(a,0,17,23,20,r[5]); fill(a,0,16,23,16,r[2]); fill(a,0,21,23,23,r[1]); fill(a,0,21,23,21,r[2])
    if col==0: fill(a,0,0,3,20 if row==2 else 23,r[5]); fill(a,4,6 if row==0 else 0,5,16 if row==2 else 23,r[2])
    if col==2: fill(a,20,0,23,20 if row==2 else 23,r[5]); fill(a,19,6 if row==0 else 0,19,16 if row==2 else 23,r[2]); fill(a,23,0,23,23,r[2])
    return a
def window(a,cx,y,st,s,lit=False,big=True):
    r=R[st['trim']]; w=4; glass=R['fire'][4] if lit else R['blue'][1]; gl2=R['fire'][3] if lit else R['blue'][3]; k=st['win']
    if k=='slit': fill(a,cx-1,y,cx,y+10,H('15151e')); fill(a,cx+1,y,cx+1,y+10,R['stone'][3]); return
    if k=='broken':
        fill(a,cx-5,y,cx+4,y+11,H('0f0f16')); 
        for d in(0,3,7): px(a,cx-5+d,y+11-d%3,R['wood'][2]); 
        line(a,cx-5,y+3,cx+4,y+9,R['wood'][1]); return
    h=12 if k!='tall' else 15
    fill(a,cx-w-1,y-1,cx+w,y+h,r[4] if st['trim'] not in('black',) else R['ochre'][3]); fill(a,cx-w,y,cx+w-1,y+h-1,glass)
    fill(a,cx-w,y,cx-w+2,y+3,gl2); fill(a,cx+1,y+5,cx+2,y+7,gl2)
    fill(a,cx-1,y,cx-1,y+h-1,r[1]); fill(a,cx-w,y+h//2,cx+w-1,y+h//2,r[1]); fill(a,cx-w,y,cx+w-1,y,r[1])
    if k in('arch','tall'):
        for d in(0,): px(a,cx-w-1,y-1,s[3]);px(a,cx+w,y-1,s[3]);fill(a,cx-w+1,y-2,cx+w-2,y-2,r[4]);px(a,cx-w,y,r[4]);px(a,cx+w-1,y,r[4])
    fill(a,cx-w-2,y+h,cx+w+1,y+h,r[5]); fill(a,cx-w-1,y+h+1,cx+w,y+h+1,s[1])
    if big and k!='tall':
        c=R[st['sh']]
        for x0 in(cx-w-5,cx+w+1):
            fill(a,x0,y,x0+3,y+h-1,c[3]); fill(a,x0,y,x0,y+h-1,c[4]); fill(a,x0+3,y,x0+3,y+h-1,c[1])
            for yy in range(y+2,y+h-1,3): fill(a,x0+1,yy,x0+2,yy,c[1])
def mk_style(n,st):
    rf,wl,tr=R[st['roof']],R[st['wall']],R[st['trim']]; gw=R[st['gw']]; gn='house_'+n
    def R_(k,a,t='wall'): reg(f'{n}_{k}',a,t,gn)
    for row,rn in enumerate('tmb'):
        for col,cn in enumerate('lmr'):
            if st['rk']=='flat': a=flatroof(rf,row,col)
            else:
                a=rooftex(st['rk'],rf,n,row); 
                if row==0: 
                    fill(a,0,0,23,3,rf[4]); fill(a,0,0,23,0,rf[5]); fill(a,0,4,23,4,rf[0])
                    for x in range(0,24,6): fill(a,x,1,x,3,rf[2])
                if row==2: fill(a,0,20,23,21,rf[1]); fill(a,0,22,23,23,rf[0]); 
                if row==2 and st['rk']=='tile':
                    for x in range(0,24,4): fill(a,x,19,x+2,21,rf[3]); px(a,x+1,20,rf[1])
                if row==2 and n=='vaestrall': fill(a,0,19,23,20,R['ochre'][3]); fill(a,0,21,23,21,R['ochre'][1])
                if col==0: fill(a,0,0,1,23,rf[5]); fill(a,2,0,2,23,rf[1])
                if col==2: fill(a,22,0,23,23,rf[1]); fill(a,21,0,21,23,rf[4])
            R_(f'roof_{rn}{cn}',a)
    # chimney / dormer (overlay)
    a=new(); fill(a,8,3,16,15,wl[3]); fill(a,14,3,16,15,wl[1]); fill(a,7,1,17,4,tr[4]); fill(a,7,4,17,4,tr[1]); fill(a,9,1,15,2,H('1b1822')); 
    for y in(7,11): fill(a,8,y,16,y,wl[2])
    shadow(a,17,15,5,3,70); R_('chimney',a)
    a=new()
    for y in range(10):
        hw=y+2; fill(a,12-hw,2+y,11+hw,2+y,rf[4] if y<2 else rf[3]); px(a,12-hw,2+y,rf[5]);px(a,11+hw,2+y,rf[1])
    fill(a,5,11,18,20,wl[4]); fill(a,9,11,14,18,R['blue'][1]); fill(a,9,11,10,13,R['blue'][3]); frame(a,8,10,15,19,tr[2]); fill(a,5,20,18,21,rf[0]); R_('dormer',a)
    # walls: top / bottom
    def wall(kind,edge):
        a=wallbase(st['wk'],wl,(n,'o' if kind=='upper' else 'u')); 
        if kind=='upper':
            fill(a,0,0,23,2,wl[0]); fill(a,0,3,23,4,wl[1])
            fill(a,0,22,23,22,tr[5] if n!='vaestrall' else R['ochre'][3]); fill(a,0,23,23,23,tr[1])
        else:
            fill(a,0,0,23,0,wl[1])
            if st['wk']!='wood':
                b=bricks(gw,(n,'so'),1,1,2,12,4); a[17:]=b[17:]; fill(a,0,17,23,17,gw[4])
            fill(a,0,23,23,23,gw[0])
        if st['wk']=='timber':
            w=R['wood']; fill(a,0,3 if kind=='upper' else 0,23,5 if kind=='upper' else 2,w[2]); fill(a,0,3 if kind=='upper' else 0,23,3 if kind=='upper' else 0,w[3])
            if kind=='upper': line(a,0,21,10,6,w[2]);line(a,1,21,11,6,w[1]); fill(a,11,5,12,21,w[2]); fill(a,13,5,13,21,w[1])
        c=tr if st['wk']!='timber' else R['wood']
        for ed,x in((0,0),(2,20)):
            if edge==ed:
                for y in range(3 if kind=='upper' else 0,24,4):
                    lw=3 if (y//4)%2 else 4
                    x0=x if ed==0 else 23-lw+0; fill(a,x0,y,x0+lw-(ed==2)*0,y+3,c[3]); fill(a,x0,y,x0+lw,y,c[4]); fill(a,x0,y+3,x0+lw,y+3,c[1])
                if ed==2: fill(a,23,3 if kind=='upper' else 0,23,23,wl[1])
        return a
    for k in('upper','lower'):
        for i,e in enumerate('lmr'): R_(f'wall_{k}_{e}',wall(k,i))
    a=wall('upper',1) if st['wk']!='timber' else wallbase('plaster',wl,(n,'tw')); 
    if st['wk']=='timber': fill(a,0,0,23,2,wl[0]);fill(a,0,3,23,5,R['wood'][2]); fill(a,0,22,23,23,R['wood'][2])
    ow=a
    a=ow.copy(); window(a,12,7,st,wl); R_('window_upper',a)
    a=ow.copy(); window(a,12,7,st,wl,True); R_('window_upper_lit',a)
    a=ow.copy(); window(a,12,7,st,wl); fl=R['green']; fill(a,5,19,18,21,R['wood'][3]); q=rng('fb',n)
    for x in range(5,19): px(a,x,18,fl[3]); px(a,x,17,[fl[4],R['red'][4],H('f0e2d0'),fl[2]][q.randrange(4)])
    R_('window_flowers',a)
    a=wall('lower',1); window(a,12,3,st,wl,big=st['wk']!='wood'); R_('window_lower',a)
    def door(a,lit=False,cx=12,w=5,arch=True):
        fill(a,cx-w-2,3,cx+w+1,23,tr[4]); fill(a,cx-w-2,3,cx-w-2,23,tr[5]); fill(a,cx+w+1,3,cx+w+1,23,tr[2]); d=R['wood'] if n not in('vaestrall','thysia') else R['black'] if n=='vaestrall' else R['blue']
        fill(a,cx-w,5,cx+w-1,23,d[2]); 
        for x in range(cx-w,cx+w,3): fill(a,x,5,x,23,d[3]); fill(a,x+2,5,x+2,23,d[1])
        fill(a,cx-w,9,cx+w-1,9,R['iron'][1]); fill(a,cx-w,18,cx+w-1,18,R['iron'][1]); px(a,cx+w-3,14,R['ochre'][4]); px(a,cx+w-3,15,R['ochre'][2])
        if arch: 
            for (x,y) in((cx-w,5),(cx-w+1,5),(cx-w,6),(cx+w-1,5),(cx+w-2,5),(cx+w-1,6)): px(a,x,y,tr[4])
        return a
    R_('doorway',door(wall('lower',1)))
    # arcade: open arch
    a=new() ; a[:]=wall('lower',1); 
    for y in range(3,24):
        for x in range(3,21):
            if y>=11 or math.hypot(x-11.5,y-11.5)<8.6: px(a,x,y,H('231d2b') if y<20 else H('342b38'))
    for x in range(1,23):
        for y in range(1,13):
            q_=math.hypot(x-11.5,y-11.5)
            if 8.6<=q_<10.4 and y<12: px(a,x,y,tr[4] if (int(math.degrees(math.atan2(y-11.5,x-11.5)))//20)%2 else tr[3])
    for x0 in(0,21): fill(a,x0,11,x0+2,23,tr[4]); fill(a,x0+2,11,x0+2,23,tr[2]); fill(a,x0,11,x0+2,12,tr[5]); fill(a,x0,13,x0+2,13,tr[1]); fill(a,x0,21,x0+2,23,tr[3])
    R_('arcade',a)
    # double gate 2x1
    a=np.concatenate([wall('lower',1),wall('lower',1)],1); door(a,cx=24,w=10); fill(a,23,5,24,23,H('1b1822')); R_('gate',a)
    # banners (overlay)
    f1,f2=R[st['flag'][0]],R[st['flag'][1]]; a=new(); fill(a,6,2,17,3,R['wood'][3]); fill(a,7,4,16,19,f1[2]); fill(a,7,4,8,19,f1[3]); fill(a,15,4,16,19,f1[1]); fill(a,7,17,16,17,f2[3]); fill(a,7,5,16,5,f2[3])
    for i in range(4): fill(a,7+i,20+i//1,16-i,20+i//1,f1[2])
    for (x,y) in((11,9),(12,9),(10,10),(13,10),(9,11),(14,11),(11,11),(12,11),(11,12),(12,12),(10,13),(13,13),(11,14),(12,14)): px(a,x,y,f2[3])
    R_('banner',a,None)
    # shop signs / lantern
    a=new(); fill(a,4,4,18,5,R['iron'][1]); fill(a,7,6,7,7,R['iron'][2]);fill(a,15,6,15,7,R['iron'][2]); fill(a,5,8,17,17,R['wood'][3]); frame(a,5,8,17,17,R['wood'][1]); fill(a,6,9,16,9,R['wood'][5])
    s=a.copy(); line(s,8,15,14,10,R['iron'][5]); line(s,9,15,14,11,R['iron'][3]); line(s,8,12,11,15,R['ochre'][3]); R_('shield_weapons',s,None)
    s=a.copy(); fill(s,10,10,12,11,R['cream'][4]); fill(s,9,12,13,15,R['red'][3]); fill(s,9,12,10,13,R['red'][5]); R_('shield_wares',s,None)
    s=a.copy(); fill(s,8,11,13,15,R['ochre'][3]); fill(s,8,10,13,11,R['cream'][5]); fill(s,14,12,14,14,R['ochre'][2]); R_('shield_tavern',s,None)
    # battlements and wall
    b=wallbase('block' if st['wk'] in('plaster','timber','wood') else st['wk'],gw if st['wk'] in('plaster','timber','wood') else wl,(n,'mz')); mr=gw if st['wk'] in('plaster','timber','wood') else wl
    a=b.copy(); a[0:8]=0
    for x in(0,12): 
        a[0:8,x:x+7]=b[8:16,x:x+7]; fill(a,x,0,x+6,1,mr[5]); fill(a,x+6,0,x+6,7,mr[1])
    fill(a,0,8,23,8,mr[5]); fill(a,0,18,23,19,mr[1]); fill(a,0,17,23,17,mr[4]); R_('battlement',a)
    a=slabs(mr,(n,'wg'),3,12); fill(a,0,0,23,1,mr[1]); R_('wall_walk',a,'fort')
    R_('rampart',b)
    a=b.copy(); fill(a,0,20,23,23,mr[1]); fill(a,0,20,23,20,mr[4]); fill(a,0,23,23,23,mr[0]); R_('rampart_foot',a)
    a=b.copy()
    q=rng('br',n); 
    for y in range(T):
        hw=7+q.randrange(-1,2)+(y//6)
        for x in range(12-hw,12+hw): a[y,x]=(0,0,0,0)
        px(a,12-hw-1,y,mr[1]);px(a,12+hw,y,mr[5])
    for i in range(9): x=q.randrange(4,20);y=q.randrange(17,23); fill(a,x,y,x+2,y+1,mr[3]); fill(a,x,y+2,x+2,y+2,mr[1])
    R_('breach',a,'plain')
for n,st in ST.items(): mk_style(n,st)
# ===== inner walls (front, 1 tile high) =====
g='inner_wall'
for nm,r,k in(('dark',R['dark'],'brick'),('marble',R['marble'],'block'),('cold',R['cold'],'block'),('glow',R['glow'],'block'),('wood',R['plank'],'wood'),('rock',R['stone'],'rock')):
    b=wallbase(k,r,('iw',nm)) if k!='rock' else None
    if k=='rock':
        b=new(); b[...,3]=255; s_=R['stone']
        for y in range(T):
            for x in range(T):
                c=2; f=(x*7+(x//5)*3+(y//9)*4)%11
                if f in(0,1): c=1
                if f in(4,5): c=3
                if (y+x//4*3)%8==0: c-=1
                if (y+x//4*3)%8==1: c+=1
                b[y,x,:3]=s_[c]
    fill(b,0,0,23,1,r[1]); fill(b,0,20,23,23,r[2]); fill(b,0,20,23,20,r[4]); fill(b,0,23,23,23,r[0])
    reg(f'inner_wall_{nm}',b,'wall',g)
    a=b.copy(); fill(a,10,8,13,9,R['iron'][2]); fill(a,11,9,12,15,R['wood'][3]); reg(f'inner_wall_{nm}_holder',a,'wall',g)
    a=b.copy(); q=rng('cr',nm); x=8
    for y in range(3,20): x+=q.choice((-1,0,1,1)); px(a,x,y,r[0]); px(a,x+1,y,r[1]); 
    for i in range(5): px(a,x-3+i,12+i,r[0])
    reg(f'inner_wall_{nm}_crack',a,'wall',g)
    a=b.copy(); fill(a,5,3,18,23,r[4]); fill(a,18,3,18,23,r[1]); fill(a,7,5,16,23,H('14121c')); px(a,7,5,r[4]);px(a,16,5,r[4]); reg(f'inner_wall_{nm}_passage',a,'plain',g)
    a=b.copy(); fill(a,5,3,18,23,r[4]); fill(a,7,5,16,23,R['wood'][2]); 
    for x in(7,10,13): fill(a,x,5,x,23,R['wood'][3]); fill(a,x+2,5,x+2,23,R['wood'][1])
    fill(a,7,9,16,9,R['iron'][2]); fill(a,7,18,16,18,R['iron'][2]); fill(a,14,13,14,14,R['ochre'][4]); reg(f'inner_wall_{nm}_doorway',a,'wall',g)
    a=b.copy(); fill(a,4,3,19,21,H('14121c')); 
    for x in range(5,20,3): fill(a,x,3,x,21,R['iron'][3]); fill(a,x+1,3,x+1,21,R['iron'][1])
    fill(a,4,11,19,12,R['iron'][2]); fill(a,4,3,19,3,R['iron'][4]); reg(f'inner_wall_{nm}_bars',a,'wall',g)
    a=b.copy(); fill(a,8,2,15,16,r[5]); fill(a,9,3,14,15,H('8fb0bd') if nm!='dark' else H('4f6a80')); fill(a,9,3,10,8,H('d9e6e2') if nm!='dark' else H('8aa3ae')); fill(a,11,3,12,15,r[2]); fill(a,9,9,14,9,r[2]); reg(f'inner_wall_{nm}_window',a,'wall',g)
# ===== temple, palace, colosseum =====
g='monument'
def column(r,h=2,broken=False):
    a=new(1,h); Hh=h*T; shadow(a,13,Hh-3,9,3); top=2 if not broken else 14
    fill(a,5,Hh-6,18,Hh-3,r[4]); fill(a,5,Hh-6,18,Hh-6,r[5]); fill(a,5,Hh-3,18,Hh-3,r[1])
    for y in range(top+5 if not broken else top,Hh-6):
        for x in range(7,17):
            c=[2,4,5,3,5,4,3,2,2,1][x-7]
            if broken and y<top+4 and (x*3)%5>y-top: continue
            px(a,x,y,r[c])
    if not broken: fill(a,4,top,19,top+3,r[4]); fill(a,4,top,19,top,r[5]); fill(a,5,top+4,18,top+4,r[1]); fill(a,4,top+3,19,top+3,r[2])
    else: fill(a,2,Hh-5,6,Hh-3,r[3])
    return a
for nm in('marble','cold','dark','glow','black'): reg(f'pillar_{nm}',column(R[nm]),'wall',g); reg(f'pillar_{nm}_broken',column(R[nm],2,True),'wall',g)
def templefront(r,acc,w=7):
    a=new(w,4); W=w*T
    for y in range(0,25):
        hw=int((y+1)/25*(W/2)); fill(a,W//2-hw,y+1,W//2+hw-1,y+1,r[3]); fill(a,W//2-hw,y+1,W//2-hw+2,y+1,r[5]); fill(a,W//2+hw-3,y+1,W//2+hw-1,y+1,r[2])
    for y in range(8,22): hw=int((y-5)/25*(W/2)); fill(a,W//2-hw,y+1,W//2+hw-1,y+1,acc[2])
    for x in range(-2,3): fill(a,W//2+x*2-1,16-abs(x)*2,W//2+x*2,20,R['ochre'][3])
    fill(a,0,26,W-1,33,r[4]); fill(a,0,26,W-1,26,r[5]); fill(a,0,33,W-1,33,r[1]); 
    for x in range(4,W-4,6): fill(a,x,28,x+2,31,r[2])
    fill(a,4,34,W-5,83,H('2a2433')); fill(a,4,34,W-5,37,H('1b1724'))
    for i in range(w+1):
        x0=round(2+i*(W-14)/w)
        if i in((w)//2,(w+1)//2) and False: continue
        for x in range(10):
            c=[2,4,5,3,5,4,3,2,2,1][x]; fill(a,x0+x,36,x0+x,82,r[c])
        fill(a,x0-1,34,x0+10,36,r[5]); fill(a,x0-1,37,x0+10,37,r[1]); fill(a,x0-1,80,x0+10,83,r[4])
    cx=W//2; fill(a,cx-4,46,cx+3,83,H('4b3a2c')); fill(a,cx-4,46,cx-4,83,R['ochre'][2]);fill(a,cx+3,46,cx+3,83,R['ochre'][2]); fill(a,cx-4,46,cx+3,46,R['ochre'][3])
    for i in range(3): fill(a,0,84+i*4,W-1,87+i*4,r[4]); fill(a,0,84+i*4,W-1,84+i*4,r[5]); fill(a,0,87+i*4,W-1,87+i*4,r[1])
    return a
reg('temple_front',templefront(R['marble'],R['blue']),'wall',g); reg('temple_old',templefront(R['cobble'],R['stone'],5),'wall',g)
def dome(r,trim,w=5,h=4,base=None):
    base=base or R['cold']; a=new(w,h); W,Hh=w*T,h*T; cx=W/2; cy=Hh*.62; rx=W*.42; ry=Hh*.5
    for y in range(Hh):
        for x in range(W):
            dx,dy=(x+.5-cx)/rx,(y+.5-cy)/ry
            if dy<=0 and dx*dx+dy*dy<=1:
                z=math.sqrt(max(0,1-dx*dx-dy*dy)); v=-dx*.55-dy*.45+z*.35; c=0 if v<-.2 else 1 if v<.15 else 2 if v<.5 else 3 if v<.8 else 4
                rib=abs((math.asin(max(-1,min(1,dx/max(.05,math.sqrt(1-dy*dy)))))/math.pi*8)%1-.5)
                if rib<.06: c=max(0,c-1)
                px(a,x,y,r[c])
    y0=int(cy); fill(a,int(cx-rx)-2,y0,int(cx+rx)+1,y0+4,trim[3]); fill(a,int(cx-rx)-2,y0,int(cx+rx)+1,y0,trim[4]); fill(a,int(cx-rx)-2,y0+4,int(cx+rx)+1,y0+4,trim[1])
    x0,x1=int(cx-rx),int(cx+rx)
    fill(a,x0,y0+5,x1-1,Hh-1,base[3]); fill(a,x0,y0+5,x1-1,y0+7,base[1])
    for x in range(x0+4,x1-8,12): fill(a,x,y0+11,x+6,Hh-6,R['blue'][0]); fill(a,x+1,y0+10,x+5,y0+10,base[5]); fill(a,x+1,y0+11,x+2,y0+15,R['blue'][3]); fill(a,x-1,Hh-5,x+7,Hh-5,base[5])
    fill(a,x1-4,y0+5,x1-1,Hh-1,base[2]); fill(a,int(cx)-2,2,int(cx)+1,int(cy-ry)+4,trim[3]); fill(a,int(cx)-1,0,int(cx),2,trim[5]); return a
reg('dome_emira',dome(R['black'],R['ochre']),'wall',g); reg('dome_bellum',dome(R['terra'],R['cream'],4,4,R['plaster']),'wall',g)
def coli():
    r=R['cream']; a=np.concatenate([bricks(r,('co',i),1,3,3,12,8,.2) for i in range(1)],1)
    for lv in range(3):
        y0=lv*24; fill(a,0,y0,23,y0+1,r[5]); fill(a,0,y0+2,23,y0+2,r[1])
        for y in range(y0+5,y0+24):
            for x in range(5,19):
                if y>=y0+12 or math.hypot(x-11.5,y-y0-12)<6.6: px(a,x,y,H('2b2230') if y-y0>7 else H('1d1722'))
        fill(a,0,y0+3,1,y0+23,r[4]);fill(a,22,y0+3,23,y0+23,r[2])
    return a
reg('colosseum_wall',coli(),'wall',g)
a=slabs(R['cream'],'tr',3,24)
for y in range(0,24,6): fill(a,0,y,23,y+1,R['cream'][5]); fill(a,0,y+2,23,y+4,R['cream'][3]); fill(a,0,y+5,23,y+5,R['cream'][1])
reg('colosseum_stands',a,'wall',g)
a=new(); a[...,3]=255; c_=R['cream']
for y in range(0,24,8): fill(a,0,y,23,y+1,c_[4]); fill(a,0,y+2,23,y+6,c_[2]); fill(a,0,y+7,23,y+7,c_[1])
REG[NAMES['colosseum_stands']]['img']=a
b=a.copy(); q=rng('crowd')
for y in(7,15,23):
    for x in range(0,24,6):
        if q.random()<.8:
            c=R[q.choice(['terra','blue','olive','cream','stone','thatch'])]; o=q.randrange(2)+x; fill(b,o,y-3,o+3,y,c[2]); fill(b,o,y-3,o,y,c[3]); fill(b,o+1,y-6,o+2,y-4,R['skin'][q.choice((1,2,3))]); fill(b,o+1,y-7,o+2,y-6,R['wood'][q.choice((0,1,3))])
reg('colosseum_crowd',b,'wall',g)
def statue(r,kind):
    a=new(1,2); shadow(a,13,44,10,3); fill(a,4,36,19,44,r[3]); fill(a,4,36,19,37,r[5]); fill(a,4,43,19,44,r[1]); fill(a,17,38,19,44,r[2])
    def bx(x0,y0,x1,y1): fill(a,x0,y0,x1,y1,r[3]); fill(a,x0,y0,x0+(x1-x0)//3,y1,r[5]); fill(a,x1-(x1-x0)//4,y0,x1,y1,r[2])
    if kind=='goddess':
        for y in range(18,36): h=3+(y-18)//5; bx(12-h,y,11+h,y)
        for x in(10,13): fill(a,x,24,x,35,r[2])
        bx(9,14,14,20)
        for i in range(6): bx(8-i,14-i,9-i,16-i); bx(14+i,14-i,15+i,16-i)
        bx(9,6,14,13); fill(a,8,6,8,15,r[4]); fill(a,15,6,15,15,r[2]); fill(a,9,5,14,5,r[4]); px(a,10,10,r[1]);px(a,13,10,r[1]); fill(a,8,4,15,4,R['ochre'][3])
    else:
        bx(8,26,10,35); bx(13,26,15,35); bx(7,16,16,26); bx(4,15,7,19); bx(16,15,19,19); bx(5,19,6,25); bx(17,19,18,25)
        bx(8,6,15,14); fill(a,9,10,14,11,r[0]); fill(a,11,3,12,6,r[4]); fill(a,11,22,12,36,R['iron'][4]); fill(a,8,24,15,25,R['iron'][3]); fill(a,7,27,16,27,r[1])
    outline(a,r[0]); return a
reg('statue_aurevia',statue(R['marble'],'goddess'),'wall',g); reg('statue_knight',statue(R['stone'],'knight'),'wall',g)
def altar(r):
    a=new(2,1); shadow(a,24,20,22,3); fill(a,3,8,44,20,r[3]); fill(a,2,5,45,8,r[5]); fill(a,2,9,45,9,r[1]); fill(a,3,19,44,20,r[1]); fill(a,18,5,29,17,R['blue'][2]); fill(a,18,16,29,17,R['ochre'][3]); 
    for x in(8,38): fill(a,x,1,x+1,5,R['cream'][5]); px(a,x,0,R['fire'][3])
    return a
reg('altar',altar(R['marble']),'wall',g); reg('altar_dark',altar(R['ash']),'wall',g)
def throne(r,cu):
    a=new(1,2); shadow(a,12,44,10,3); fill(a,4,8,19,42,r[2]); fill(a,4,8,5,42,r[4]); fill(a,18,8,19,42,r[1]); fill(a,7,13,16,30,cu[2]); fill(a,7,13,8,30,cu[3]); fill(a,3,28,20,33,r[3]); fill(a,6,29,17,33,cu[3]); fill(a,2,26,5,40,r[3]); fill(a,18,26,21,40,r[2]); fill(a,2,26,5,26,r[5]);fill(a,18,26,21,26,r[5])
    for i,x in enumerate((4,8,11,15,18)): fill(a,x,4+abs(i-2),x+1,8,r[4])
    fill(a,11,5,12,6,cu[4]); outline(a,r[0]); return a
reg('throne_adolla',throne(R['wood'],R['blue']),'fort',g); reg('throne_vaestrall',throne(R['black'],R['red']),'fort',g)
def coffin(r,op=False):
    a=new(1,2); shadow(a,13,42,11,4); fill(a,3,6,20,42,r[2]); fill(a,3,6,20,38,r[4]); fill(a,3,6,4,38,r[5]); fill(a,19,6,20,38,r[2]); fill(a,3,39,20,42,r[1])
    if op: fill(a,6,9,17,35,H('17131d')); fill(a,14,12,22,40,r[3]); fill(a,14,12,14,40,r[5])
    else: fill(a,9,10,14,15,r[3]); fill(a,8,16,15,33,r[3]); fill(a,8,16,8,33,r[5]); fill(a,11,18,12,32,R['iron'][3]); fill(a,9,21,14,21,R['iron'][2])
    return a
reg('sarcophagus',coffin(R['stone']),'wall',g); reg('sarcophagus_open',coffin(R['stone'],True),'wall',g)
for i in range(3):
    a=new(); shadow(a,12,20,9,3); s=R['stone']; 
    if i<2:
        fill(a,6,6,17,19,s[3]); fill(a,7,5 if i else 4,16,6,s[4]); fill(a,6,6,7,19,s[5]); fill(a,16,6,17,19,s[1]); fill(a,9,9,14,9,s[1]); fill(a,9,12,13,12,s[1])
        if i: line(a,12,5,9,19,s[0]); fill(a,5,17,9,19,R['grass'][3])
    else: fill(a,11,3,13,19,R['wood'][3]); fill(a,6,7,18,9,R['wood'][4]); fill(a,6,9,18,9,R['wood'][1])
    reg(f'grab{i}',a,'wall',g)
# ===== town and camp objects =====
g='object'
def crate(a,x,y,s=11,r=None):
    r=r or R['wood']; fill(a,x,y,x+s,y+s,r[3]); fill(a,x,y,x+s,y+3,r[5]); frame(a,x,y+4,x+s,y+s,r[1]); fill(a,x+1,y+4,x+s-1,y+4,r[4]); line(a,x+2,y+s-1,x+s-2,y+6,r[2]); frame(a,x,y,x+s,y+s,r[0])
def barrel(a,x,y):
    r=R['wood']; 
    for i in range(10): c=[2,4,5,4,3,3,2,2,1,1][i]; fill(a,x+i,y+(1 if i in(0,9) else 0),x+i,y+13-(1 if i in(0,9) else 0),r[c])
    fill(a,x+1,y,x+8,y+2,r[4]); fill(a,x+2,y+1,x+7,y+1,r[1])
    for yy in(y+4,y+10): fill(a,x,yy,x+9,yy,R['iron'][3])
    for yy in range(y+1,y+13): px(a,x-1,yy,r[0]);px(a,x+10,yy,r[0])
    fill(a,x+1,y-1,x+8,y-1,r[0]); fill(a,x+1,y+14,x+8,y+14,r[0])
def S1(name,fn,terrain='wall',w=1,h=1,sh=True,grp=None):
    a=new(w,h); 
    if sh: shadow(a,w*12+1,h*24-4,w*10.5,3)
    b=np.zeros_like(a); fn(b); over(a,b); reg(name,a,terrain,grp or g)
S1('crate',lambda a:crate(a,5,7,13)); S1('crates',lambda a:(crate(a,1,10,11),crate(a,12,10,11),crate(a,7,1,10)))
S1('fruit_crate',lambda a:(crate(a,4,8,14),[fill(a,6+(i%4)*3,8+(i//4)*2,8+(i%4)*3,9+(i//4)*2,R['red'][3+(i%3==0)] if i%2 else R['ochre'][4]) for i in range(8)]),'fort')
S1('barrel',lambda a:barrel(a,7,6)); S1('barrels',lambda a:(barrel(a,2,7),barrel(a,13,7),barrel(a,8,2)))
def sack(a,x,y): 
    r=R['thatch']; fill(a,x,y+3,x+9,y+10,r[3]); fill(a,x+1,y+2,x+8,y+11,r[3]); fill(a,x+1,y+3,x+3,y+8,r[4]); fill(a,x+7,y+4,x+9,y+10,r[2]); fill(a,x+3,y,x+6,y+1,r[4]); fill(a,x+3,y+2,x+6,y+2,r[1])
S1('sacks',lambda a:(sack(a,2,9),sack(a,12,9),sack(a,7,4),outline(a,R['wood'][0])),'fort')
def vase(a,x,y,r): fill(a,x+2,y,x+5,y+1,r[4]); fill(a,x+3,y+2,x+4,y+2,r[2]); fill(a,x,y+3,x+7,y+8,r[3]); fill(a,x+1,y+3,x+2,y+7,r[5]); fill(a,x+1,y+9,x+6,y+11,r[2]); fill(a,x+6,y+4,x+7,y+8,r[1])
S1('amphorae',lambda a:(vase(a,3,9,R['terra']),vase(a,13,9,R['ochre']),vase(a,8,3,R['terra']),outline(a,R['terra'][0])))
def stall(c1,c2,goods):
    def f(a):
        w=R['wood']; fill(a,3,18,5,43,w[3]);fill(a,42,18,44,43,w[2]); fill(a,2,30,45,41,w[3]); fill(a,2,30,45,31,w[5]); fill(a,2,40,45,41,w[1])
        for x in range(6,45,8): fill(a,x,32,x,40,w[2])
        q=rng(goods)
        for x in range(4,43,4):
            c=R[q.choice(goods.split())]; fill(a,x,26,x+2,29,c[3]); fill(a,x,26,x+1,26,c[4]); 
        for x in range(0,48):
            s=c1 if (x//6)%2 else c2
            for y in range(4,22):
                c=4 if y<7 else 3 if y<17 else 2
                px(a,x,y,s[c])
            for y in range(22,25 if x%6 in(1,2,3,4) else 23): px(a,x,y,s[1])
        fill(a,0,3,47,3,w[1]); fill(a,2,25,45,25,H('2b2230'))
    return f
for i,(c1,c2,gd) in enumerate((('red','cream','red ochre leaf'),('blue','cream','cold blue iron'),('green','cream','leaf terra ochre'),('ochre','cream','purple red terra'))): S1(f'market_stall{i}',stall(R[c1],R[c2],gd),'wall',2,2)
def cart(a,load=True):
    w=R['wood']; fill(a,4,10,38,20,w[3]); fill(a,4,10,38,11,w[5]); fill(a,4,19,38,20,w[1]); fill(a,38,17,46,18,w[4])
    for x in range(8,38,6): fill(a,x,12,x,19,w[2])
    if load: 
        for x in(7,16,25): sack(a,x,1)
        fill(a,4,10,38,11,w[5])
    for cx in(12,31):
        for y in range(24):
            for x in range(48):
                q=math.hypot(x-cx,y-17.5)
                if 4<q<=5.6: px(a,x,y,w[1])
                elif q<=4: 
                    if x==cx or y==17 or q<1.5: px(a,x,y,w[4])
S1('cart',lambda a:cart(a),'wall',2); S1('cart_empty',lambda a:cart(a,False),'wall',2)
def well(a):
    s=R['stone']; w=R['wood']
    for y in range(26,45):
        for x in range(4,44):
            dx=(x-23.5)/19; 
            if y<38 and dx*dx+((y-33)/7)**2<=1: px(a,x,y,s[4] if dx*dx+((y-33)/7)**2>.62 else R['water'][1 if y<33 else 2])
            elif y>=33 and dx*dx+((y-38)/7)**2<=1: px(a,x,y,s[1] if (y%4==0 or (x+(y//4)*4)%8==0) else s[3 if x<24 else 2])
    fill(a,6,10,8,32,w[3]); fill(a,39,10,41,32,w[2]); 
    for y in range(9): fill(a,3-0+0*y,3+y,44,3+y,R['terra'][4 if y<2 else 3 if y%3 else 1])
    fill(a,9,16,38,17,w[2]); fill(a,23,18,23,24,w[4]); fill(a,21,24,26,28,w[4]); fill(a,21,24,26,24,R['iron'][3]); outline(a,w[0])
S1('well',well,'wall',2,2)
def fountain(a):
    s=R['marble']; wt=R['water']
    for y in range(18,46):
        for x in range(1,47):
            dx=(x-23.5)/22; q=dx*dx+((y-31)/12)**2; q2=dx*dx+((y-35)/11)**2
            if q<=1: px(a,x,y,s[4] if q>.76 else (wt[4] if (x+y*2)%9<2 else wt[3]))
            elif y>=31 and q2<=1: px(a,x,y,s[2 if x<30 else 1])
    fill(a,21,12,26,32,s[3]); fill(a,21,12,22,32,s[5]); fill(a,15,14,32,17,s[4]); fill(a,15,14,32,14,s[5]); fill(a,15,18,32,18,s[1])
    for i in range(8): px(a,14-i//3,18+i*2,wt[5]);px(a,33+i//3,18+i*2,wt[5]);px(a,14-i//3,19+i*2,wt[4]);px(a,33+i//3,19+i*2,wt[4])
    for i in range(5): px(a,23-i,12-6+i,wt[5]);px(a,24+i,12-6+i,wt[5])
S1('fountain',fountain,'wall',2,2)
def tent(c,t2):
    def f(a):
        for y in range(4,42):
            hw=int(3+(y-4)*.5); fill(a,24-hw,y,23+hw,y,c[3]); fill(a,24-hw,y,24-hw//2,y,c[4]); fill(a,24+hw//3,y,23+hw,y,c[2]); px(a,24-hw,y,c[5]);px(a,23+hw,y,c[0])
            if y>18: h=(y-18)//3; fill(a,24-h,y,23+h,y,H('1d1822'))
        fill(a,3,40,18,41,t2[3]);fill(a,30,40,45,41,t2[2]); fill(a,23,0,24,5,R['wood'][3]); fill(a,25,0,31,3,t2[3])
    return f
S1('tent',tent(R['cream'],R['blue']),'fort',2,2); S1('tent_vaestrall',tent(R['black'],R['ochre']),'fort',2,2); S1('tent_red',tent(R['red'],R['ochre']),'fort',2,2)
def anvil(a): i=R['iron']; fill(a,7,14,16,20,R['wood'][2]); fill(a,4,7,19,10,i[3]); fill(a,4,7,19,7,i[5]); fill(a,2,8,4,9,i[3]); fill(a,9,11,14,13,i[2]); outline(a,i[0])
S1('anvil',anvil)
def forge(a): 
    s=R['dark']; b=bricks(s,'fo',2,2); a[8:44,4:44]=b[8:44,4:44]; fill(a,4,8,43,9,s[4]); fill(a,14,24,33,42,H('15101a')); fill(a,16,36,31,41,R['fire'][2]); fill(a,18,34,29,38,R['fire'][3]); fill(a,21,36,26,39,R['fire'][5]); fill(a,16,0,31,8,s[2]); fill(a,16,0,31,1,s[4])
S1('forge',forge,'wall',2,2)
def shelf(books):
    def f(a):
        w=R['wood']; fill(a,1,2,22,45,w[2]); fill(a,1,2,22,4,w[4]); frame(a,1,2,22,45,w[0]); q=rng('bk',books)
        for y in(7,17,27,37):
            fill(a,3,y,20,y+7,w[0]); x=3
            while x<20:
                c=R[q.choice(['red','blue','green','ochre','purple','cream'])]; h=q.randrange(4,8); bw=q.choice((1,2,2)); 
                if q.random()<.9 and books: fill(a,x,y+8-h,min(20,x+bw-1),y+7,c[3]); px(a,x,y+8-h,c[4])
                x+=bw
            fill(a,2,y+8,21,y+8,w[4])
    return f
S1('shelf_books',shelf(1),'wall',1,2)
def table(w_):
    def f(a):
        w=R['wood']; W=w_*T; fill(a,3,15,5,21,w[1]);fill(a,W-6,15,W-4,21,w[1]); fill(a,1,5,W-2,14,w[4]); fill(a,1,5,W-2,5,w[5]); fill(a,1,14,W-2,16,w[2]); outline(a,w[0])
    return f
S1('table',table(2),'wall',2); S1('table_map',lambda a:(table(2)(a),fill(a,9,6,38,13,R['cream'][4]),line(a,12,11,20,8,R['terra'][3]),line(a,20,8,33,10,R['terra'][3]),fill(a,30,7,34,8,R['blue'][3])),'wall',2)
S1('stool',lambda a:(fill(a,7,10,16,14,R['wood'][4]),fill(a,7,15,8,19,R['wood'][2]),fill(a,15,15,16,19,R['wood'][2]),outline(a,R['wood'][0])),'plain')
def bed(a): fill(a,3,3,20,43,R['wood'][2]); fill(a,4,8,19,40,R['cream'][4]); fill(a,6,9,17,15,R['cream'][5]); fill(a,4,19,19,40,R['blue'][3]); fill(a,4,19,19,21,R['blue'][4]); fill(a,17,19,19,40,R['blue'][2]); outline(a,R['wood'][0])
S1('bed',bed,'wall',1,2)
S1('cauldron',lambda a:(fill(a,5,9,18,18,R['iron'][1]),fill(a,4,8,19,10,R['iron'][3]),fill(a,6,9,17,9,R['leaf'][3]),fill(a,6,12,7,16,R['iron'][2]),outline(a,R['iron'][0])))
def anchor(a): i=R['iron']; fill(a,11,4,13,20,i[3]); fill(a,7,7,17,8,i[4]); fill(a,10,1,14,4,i[3]); fill(a,12,2,12,3,H('1b1822')); [px(a,12-k,20-k//2,i[3]) or px(a,12+k,20-k//2,i[2]) for k in range(8)]; [px(a,12-k,21-k//2,i[2]) or px(a,12+k,21-k//2,i[1]) for k in range(8)]; outline(a,i[0])
S1('anchor',anchor,None); S1('net',lambda a:[px(a,x,y,R['thatch'][3]) for y in range(6,20) for x in range(3,21) if (x+y)%4==0 or (x-y)%4==0],None)
S1('fish_crate',lambda a:(crate(a,4,8,14),[fill(a,6+k*4,9,8+k*4,10,R['cold'][3+k%2]) for k in range(3)]))
def wreck(a): crate(a,2,9,8,R['ash']); q=rng('wr'); [line(a,q.randrange(2,22),q.randrange(8,21),q.randrange(2,22),q.randrange(8,21),R[q.choice(['ash','wood','cobble'])][q.randrange(1,4)]) for _ in range(12)]
S1('wreckage',wreck); 
def rubble(r):
    def f(a):
        q=rng('ru',r)
        for i in range(16): x,y=q.randrange(1,20),q.randrange(9,20); s=q.choice((1,2,3)); fill(a,x,y,x+s+1,y+s,R[r][3]); fill(a,x,y,x+s+1,y,R[r][5]); fill(a,x,y+s,x+s+1,y+s,R[r][1])
    return f
for r in('cobble','marble','dark'): S1(f'rubble_{r}',rubble(r),'mountain')
S1('straw_bale',lambda a:(fill(a,3,7,20,19,R['thatch'][3]),fill(a,3,7,20,9,R['thatch'][5]),fill(a,8,7,9,19,R['wood'][2]),fill(a,15,7,16,19,R['wood'][2]),outline(a,R['thatch'][0])),'fort')
S1('weapon_rack',lambda a:(fill(a,2,17,21,19,R['wood'][3]),[ (fill(a,x,3,x,17,R['wood'][4]),fill(a,x-1,2,x+1,5,R['iron'][4])) for x in(5,10,15,19)],fill(a,2,10,21,11,R['wood'][2])))
def dummy(a): fill(a,11,8,13,43,R['wood'][3]); fill(a,3,18,20,20,R['wood'][4]); fill(a,7,15,16,31,R['thatch'][3]); fill(a,7,15,9,31,R['thatch'][4]); fill(a,8,5,15,13,R['thatch'][4]); fill(a,7,22,16,23,R['wood'][2]); outline(a,R['wood'][0])
S1('training_dummy',dummy,'wall',1,2)
def windmill(a):
    c=R['cream']; w=R['wood']
    for y in range(26,94): hw=13+(y-26)*.16; [px(a,int(36+x),y,c[5 if x<-hw*.6 else 4 if x<hw*.1 else 3 if x<hw*.6 else 2]) for x in range(-int(hw),int(hw))]
    for y in range(12,28): hw=2+(y-12)*.85; [px(a,int(36+x),y,R['terra'][4 if x<-hw*.3 else 3 if x<hw*.4 else 1]) for x in range(-int(hw),int(hw))]
    fill(a,31,76,40,93,w[2]); fill(a,31,76,32,93,w[3]); fill(a,33,50,39,58,R['blue'][1]); frame(a,32,49,40,59,w[3])
    for an in(.5,.5+math.pi/2,.5+math.pi,.5+3*math.pi/2):
        for t in np.arange(3,32,.5):
            t=float(t); x,y=36+math.cos(an)*t,34+math.sin(an)*t; px(a,int(x),int(y),w[1]);px(a,int(x)+1,int(y),w[3])
            if t>7:
                for k in np.arange(2,8,.5): px(a,int(x-math.sin(an)*k),int(y+math.cos(an)*k),c[5] if (int(t)%5 and k<7) else w[4])
    fill(a,34,32,38,36,w[4]); outline(a,w[0])
S1('windmill',windmill,'wall',3,4)
def lighthouse(a):
    c=R['marble']
    for y in range(26,116): hw=9+(y-26)*.07; [px(a,int(24+x),y,(R['red'] if (y//18)%2 else c)[4 if x<-hw*.3 else 3 if x<hw*.4 else 2]) for x in range(-int(hw),int(hw))]
    fill(a,12,24,36,27,R['iron'][2]); fill(a,16,12,32,23,R['fire'][4]); fill(a,20,14,27,22,R['fire'][5]); 
    for x in(16,24,32): fill(a,x,12,x,23,R['iron'][1])
    for y in range(10): fill(a,24-y,3+y,24+y,3+y,R['red'][3 if y%3 else 2])
    fill(a,20,100,28,115,R['wood'][2]); outline(a,R['dark'][0])
S1('lighthouse',lighthouse,'wall',2,5)
# ===== ship =====
g='ship'
def hull(part,face):
    a=new(); w=R['plank']
    if face=='above': 
        a[:]=planks(w,'hu',3); fill(a,0,0,23,2,w[5]); fill(a,0,3,23,4,w[3]); fill(a,0,5,23,6,w[0]); [fill(a,x,0,x+1,6,w[1]) for x in range(4,24,10)]
    if face=='below':
        fill(a,0,0,23,2,w[5]); fill(a,0,3,23,4,w[3]); fill(a,0,5,23,5,w[0])
        for y in range(6,22): fill(a,0,y,23,y,w[[3,2,2,2,1][y%5]])
        fill(a,0,18,23,19,R['wood'][0]); fill(a,0,22,23,23,R['sea'][4]); fill(a,0,23,23,23,R['sea'][3]); fill(a,8,9,15,14,H('17131d')); frame(a,7,8,16,15,w[4])
    if face=='left': a[:]=planks(w,'hl',3); fill(a,0,0,2,23,w[5]); fill(a,3,0,4,23,w[2]); fill(a,5,0,5,23,w[0])
    if face=='right': a[:]=planks(w,'hl',3); fill(a,21,0,23,23,w[4]); fill(a,19,0,20,23,w[2]); fill(a,18,0,18,23,w[0]); fill(a,23,0,23,23,w[1])
    return a
for f in('above','below','left','right'): reg(f'railing_{f}',hull(0,f),'wall',g)
def tip(left,cols,rows):
    """Bow/stern as a triangle: rows deck rows high, the hull side follows the lower edge"""
    w=R['plank']; W=cols*T; D=rows*T; a=new(cols,rows+1); tx=planks(w,'sd',3); face=REG_SIDE()
    for x in range(W):
        e=(x+2)/W; half=max(1.5,D/2*e); t,b=int(round(D/2-half)),int(round(D/2+half))-1; X=x if left else W-1-x
        for y in range(t,b+1):
            u,v=y-t,b-y; c=tx[y%T,X%T,:3]
            if u<=2: c=w[5] if u<2 else w[4]
            elif u<=5: c=w[2]
            elif u==6: c=w[0]
            if v<=3: c=[w[2],w[4],w[4],w[5]][v]
            elif v==4: c=w[1]
            if x<3: c=w[4]
            a[y,X]=(*[int(q) for q in c],255)
        for k in range(24): 
            if b+1+k<a.shape[0]: a[b+1+k,X]=face[k,X%T]
        if x<3:
            for k in range(0,20): px(a,X,b+1+k,w[5 if x==0 else 4])
    return a
def REG_SIDE():
    a=new(); w=R['plank']
    for y in range(0,20): fill(a,0,y,23,y,w[[3,2,2,2,1][y%5]])
    fill(a,0,0,23,0,w[0]); fill(a,0,1,23,2,w[4]); fill(a,0,3,23,3,w[1]); fill(a,0,16,23,17,R['wood'][0]); fill(a,0,20,23,20,R['wood'][0])
    for x in range(T): px(a,x,21,R['sea'][5 if x%7<5 else 4]); px(a,x,22,R['sea'][4 if x%5<3 else 3]); a[23,x]=(18,30,50,90)
    return a
def bow(left): return tip(left,3,4)
reg('prow_left',bow(True),'wall',g); reg('prow_right',bow(False),'wall',g)
def mast(sail,flag):
    def f(a):
        w=R['wood']; fill(a,46,6,50,115,w[3]); fill(a,46,6,46,115,w[5]); fill(a,50,6,50,115,w[1])
        fill(a,10,18,86,20,w[3]); fill(a,10,21,86,21,w[1])
        for y in range(22,76):
            b=int(6*math.sin((y-22)/54*math.pi)); 
            for x in range(14-b//3,83+b//3):
                v=(x-48)/36; c=5 if v<-.4 else 4 if v<.25 else 3
                if (x-14)%23==0: c-=1
                if y>70: c-=1
                px(a,x,y,sail[max(0,c)])
        fill(a,48,0,49,6,w[3]); fill(a,50,0,62,5,flag[2]); fill(a,50,0,62,1,flag[3]); fill(a,42,110,54,117,w[2]); outline(a,w[0])
    return f
S1('mast',mast(R['cream'],R['blue']),'wall',4,5,sh=False); S1('mast_pirate',mast(R['black'],R['black']),'wall',4,5,sh=False); S1('mast_vaestrall',mast(R['cold'],R['black']),'wall',4,5,sh=False)
def cannon(a): i=R['iron']; fill(a,6,14,17,19,R['wood'][3]); fill(a,4,7,20,13,i[1]); fill(a,4,7,20,8,i[3]); fill(a,19,6,22,14,i[2]); fill(a,5,18,8,21,R['wood'][1]); fill(a,14,18,17,21,R['wood'][1]); outline(a,i[0])
S1('cannon',cannon); 
def wheel(a):
    for y in range(24):
        for x in range(24):
            q=math.hypot(x-11.5,y-10); 
            if 6<q<8.2: px(a,x,y,R['wood'][3 if x<12 else 2])
    for k in range(8): an=k*math.pi/4; line(a,11,10,int(11.5+math.cos(an)*10),int(10+math.sin(an)*9),R['wood'][4])
    fill(a,10,17,13,22,R['wood'][2])
S1('ships_wheel',wheel); S1('rope_coil',lambda a:[px(a,x,y,R['thatch'][3 if int(math.hypot(x-12,(y-14)*1.4))%3 else 1]) for y in range(6,22) for x in range(3,21) if math.hypot(x-12,(y-14)*1.4)<9],None)
S1('cargo_hatch',lambda a:(fill(a,2,3,21,20,R['wood'][1]),[fill(a,x,4,x+1,19,R['wood'][3]) for x in range(4,20,4)],[fill(a,3,y,20,y,R['wood'][2]) for y in range(6,20,4)]),'plain',sh=False)
def post(a): fill(a,8,2,15,20,R['wood'][3]); fill(a,8,2,9,20,R['wood'][4]); fill(a,14,2,15,20,R['wood'][1]); fill(a,8,1,15,4,R['wood'][5]); fill(a,7,9,16,11,R['thatch'][3]); outline(a,R['wood'][0])
S1('bollard',post)
def boat(a):
    """rowing boat, bow and stern in steps"""
    w=R['plank']
    for x in range(1,47):
        e=min(3,min(x,47-x)//5); t=10-2*e; b=(11,12,13,14)[e]
        for y in range(t,b+1): px(a,x,y,w[5] if y==t or y==b else w[4] if y==t+1 else w[0] if y==t+2 else w[1])
        for k in range(1,6): px(a,x,b+k,w[[3,2,2,1,0][k-1]])
        px(a,x,b+7,R['sea'][4])
    for x in(14,23,32): fill(a,x,6,x+2,13,w[4]); fill(a,x,6,x,13,w[5]); fill(a,x+3,7,x+3,13,w[0])
    line(a,18,2,29,12,w[5]); line(a,18,3,29,13,w[2]); foam=[(x,y) for y in range(24) for x in range(48) if a[y,x,3] and tuple(a[y,x,:3])==R['sea'][4]]
    for x,y in foam: a[y,x]=0
    outline(a,w[0])
    for x,y in foam: px(a,x,min(23,y),R['sea'][4])
S1('rowboat',boat,'wall',2,sh=False)
# ===== game mechanics =====
g='mechanism'
def chest(r,op):
    def f(a):
        t=R['iron']; fill(a,3,10,20,19,r[3]); fill(a,3,18,20,19,r[1]); 
        if op: fill(a,3,2,20,8,r[2]); fill(a,3,2,20,2,r[4]); fill(a,4,8,19,12,H('17131d'))
        else: fill(a,3,5,20,11,r[4]); fill(a,4,4,19,4,r[5]); fill(a,3,11,20,11,r[0]); fill(a,10,9,13,14,R['ochre'][4]); fill(a,11,11,12,13,R['ochre'][0])
        for x in(5,17): fill(a,x,4 if not op else 2,x+1,19,t[3])
        outline(a,r[0])
    return f
S1('chest',chest(R['wood'],0)); S1('chest_open',chest(R['wood'],1)); S1('chest_ornate',chest(R['blue'],0)); S1('chest_ornate_open',chest(R['blue'],1))
def lever(l): return lambda a:(fill(a,6,14,17,19,R['stone'][3]),fill(a,6,14,17,14,R['stone'][5]),line(a,12,14,5 if l else 18,4,R['iron'][4]),line(a,13,14,6 if l else 19,4,R['iron'][2]),fill(a,4 if l else 17,2,6 if l else 19,4,R['red'][3]),outline(a,R['dark'][0]))
S1('lever_an',lever(1)); S1('lever_off',lever(0))
def plate(on):
    a=new(); s=R['stone']; fill(a,3,3,20,20,s[1]); fill(a,4,4,19,18 if not on else 19,s[4 if not on else 2]); 
    if not on: fill(a,4,4,19,4,s[5]); fill(a,4,17,19,18,s[2])
    frame(a,8,8,15,14,s[2 if not on else 1]); return a
reg('pressure_plate',plate(0),'plain',g); reg('pressure_plate_an',plate(1),'plain',g)
def gate(op):
    a=new(2,2); s=R['dark']; b=bricks(s,'ga',2,2,3); a[:]=b; fill(a,8,6,39,47,H('14121a')); 
    for (x,y) in((8,6),(9,6),(8,7),(39,6),(38,6),(39,7)): px(a,x,y,s[3])
    frame(a,6,4,41,47,s[4]); yb=14 if op else 47
    if op: a[30:48,8:40]=0
    for x in range(10,40,5): fill(a,x,6,x+1,yb,R['iron'][3]); fill(a,x+1,6,x+1,yb,R['iron'][1])
    for y in range(11,yb,8): fill(a,8,y,39,y+1,R['iron'][2])
    return a
reg('portcullis_closed',gate(0),'wall',g); reg('portcullis_open',gate(1),'plain',g)
def winch(a): w=R['wood']; fill(a,3,8,5,20,w[3]);fill(a,18,8,20,20,w[2]); fill(a,6,9,17,16,w[4]); [fill(a,x,9,x,16,R['iron'][3]) for x in range(7,18,2)]; fill(a,20,10,22,11,R['iron'][4]); outline(a,w[0])
S1('winch',winch); S1('chains',lambda a:[fill(a,x+(y//3%2),y,x+1+(y//3%2),y+1,R['iron'][4 if y%2 else 2]) for x in(6,16) for y in range(0,20,3)],None,sh=False)
def ballista(a):
    w=R['wood']; i=R['iron']; fill(a,8,28,39,36,w[3]); fill(a,8,28,39,29,w[5]); fill(a,20,8,27,38,w[4]); fill(a,26,8,27,38,w[2]); 
    for k in range(18): px(a,23-k,14+k//3,w[2]);px(a,23-k,15+k//3,w[4]);px(a,24+k,14+k//3,w[2]);px(a,24+k,15+k//3,w[3])
    line(a,6,20,23,30,R['cream'][3]); line(a,41,20,24,30,R['cream'][3]); fill(a,23,2,24,30,i[4]); fill(a,22,2,25,5,i[5]); fill(a,8,36,13,43,w[1]);fill(a,34,36,39,43,w[1]); outline(a,w[0])
S1('ballista',ballista,'fort',2,2)
def catapult(a):
    w=R['wood']; fill(a,6,30,41,36,w[3]); fill(a,6,30,41,31,w[5]); line(a,14,30,36,8,w[4]);line(a,15,30,37,8,w[3]);line(a,16,30,38,8,w[1]); fill(a,34,3,42,10,w[2]); fill(a,35,2,41,6,R['stone'][3]); fill(a,22,14,25,30,w[4])
    for cx in(12,35):
        for y in range(28,46):
            for x in range(48):
                if math.hypot(x-cx,y-37)<=7: px(a,x,y,w[1] if math.hypot(x-cx,y-37)>5 else w[3])
    outline(a,w[0])
S1('catapult',catapult,'fort',2,2)
def fortt(a):
    s=R['stone']; b=bricks(s,'ft',1,1,3); a[6:22,2:22]=b[6:22,2:22]; 
    for x in(2,8,14,19): fill(a,x,2,x+2,6,s[4]); fill(a,x,2,x+2,2,s[5])
    fill(a,2,6,21,6,s[5]); fill(a,9,13,14,21,H('17131d')); fill(a,10,12,13,12,H('17131d')); fill(a,20,7,21,21,s[1]); outline(a,s[0])
S1('fort',fortt,'fort')
def nexus(f):
    a=new(); gl=R['gold']; c=[2,3,4,3][f]
    for y in range(T):
        for x in range(T):
            u,v=x-11.5,y-11.5; q=math.hypot(u,v); an=math.degrees(math.atan2(v,u))%60
            if 9.2<q<10.4: px(a,x,y,gl[c])
            elif 5.2<q<6.2: px(a,x,y,gl[c-1])
            elif 6<q<9.4 and (an<7 or an>53): px(a,x,y,gl[c-1])
            elif q<2: px(a,x,y,gl[min(5,c+1)])
            elif q<9.2 and (x+y)%4==0 and f%2: px(a,x,y,gl[1],110)
    return a
for f in range(4): reg('nexus_symbol'+('' if f==0 else f'~{f}'),nexus(f),'fort',g)
S1('crypt_gate',lambda a:(a.__setitem__((slice(0,48),slice(0,48)),bricks(R['stone'],'gt',2,2,2)),fill(a,12,10,35,47,H('0e0c14')),frame(a,10,8,37,47,R['stone'][5]),frame(a,11,9,36,47,R['stone'][3])),'plain',2,2,sh=False)
# the Dajjal's tower (base, repeatable middle)
def tower(part):
    r=R['ash']; a=np.concatenate([bricks(r,('tw',i),1,3,2,12,8,.4) for i in range(5)],1)
    for x in range(120):
        v=(x-60)/60; k=1.15-abs(v+.35)*.75; a[:,x,:3]=np.clip(a[:,x,:3]*k,0,255)
    for x0 in(0,28,86,112): fill(a,x0,0,x0+7,71,r[2]); fill(a,x0,0,x0+1,71,r[4]); fill(a,x0+6,0,x0+7,71,r[0])
    if part=='bases':
        for y in range(14,72):
            for x in range(42,78):
                if y>34 or math.hypot(x-59.5,(y-34)*.9)<18: px(a,x,y,H('08070d') if abs(x-59.5)<14 else r[1])
        fill(a,0,66,41,71,r[3]); fill(a,78,66,119,71,r[3]); fill(a,0,66,41,66,r[5]); fill(a,78,66,119,66,r[5])
    if part=='middle':
        for cx in(18,60,101): fill(a,cx-2,16,cx+1,44,R['umbra'][0]); fill(a,cx-1,20,cx,40,R['umbra'][3]); fill(a,cx-1,26,cx,34,R['umbra'][4])
    if part=='above':
        for i,x in enumerate(range(0,120,10)): h=int(26+14*math.sin(i*2.1)); a[:h,x:x+10]=0; fill(a,x,h,x+9,h+1,r[4])
    return a
for p in('above','middle','bases'): reg(f'dajjal_tower_{p}',tower(p),'wall' if p!='bases' else 'wall',g)
for nm,c in(('umbra','umbra'),('ice','cold'),('amber','ochre')):
    def cr(a,c=R[c]):
        for (cx,h,hw) in((6,9,2),(17,11,2),(12,17,3)):
            b=np.zeros_like(a)
            for y in range(h):
                q=min(hw,int((y+1)*.7))
                for x in range(-q,q+1): px(b,cx+x,20-h+y,c[5 if x==-q and y>1 else 4 if x<0 else 3 if x==0 else 1])
            outline(b,c[0]); over(a,b)
        fill(a,3,20,20,21,c[1])
    S1(f'crystal_{nm}',cr)
# ===== effects (animated) =====
g='effect'
def flame(a,cx,by,h,w,f,seed):
    q=rng('fl',f,seed); F=R['fire']
    for y in range(h):
        t=y/h; hw=w*(1-t)**.7*(.75+.25*math.sin(t*6+f*1.57+seed)); off=math.sin(t*4+f*1.57+seed)*1.6*t
        for x in range(-int(hw)-1,int(hw)+2):
            e=abs(x)/(hw+.6); 
            if e>1: continue
            v=(1-e)*(1-t*.7); c=5 if v>.72 else 4 if v>.5 else 3 if v>.28 else 2 if v>.1 else 1
            px(a,int(cx+x+off),by-y,F[c])
    for i in range(2): px(a,cx+q.randrange(-w,w+1),by-h-q.randrange(0,3),F[3])
for f in range(4):
    s='' if f==0 else f'~{f}'
    a=new(); flame(a,6,21,12,4,f,0); flame(a,18,21,11,4,f,2); flame(a,12,22,18,5,f,1); reg('blaze'+s,a,'fire',g)
    a=new(); shadow(a,12,20,10,3); w=R['wood']; line(a,4,20,18,15,w[3]);line(a,4,21,18,16,w[1]);line(a,6,15,20,20,w[4]);line(a,6,16,20,21,w[2]); [fill(a,x,y,x+2,y+1,R['stone'][3]) for x,y in((2,18),(5,21),(10,22),(16,21),(20,18))]; flame(a,12,19,14,5,f,3); reg('campfire'+s,a,'fire',g)
    a=new(); fill(a,11,11,12,19,R['wood'][3]); fill(a,10,10,13,11,R['iron'][3]); flame(a,11,10,8,2,f,1); reg('torch'+s,a,None,g)
    a=new(1,2); shadow(a,12,44,7,3); i=R['iron']; fill(a,11,24,12,43,i[2]); fill(a,11,24,11,43,i[4]); fill(a,6,20,17,24,i[2]); fill(a,6,20,17,20,i[4]); fill(a,8,42,15,43,i[3]); flame(a,11,20,14,5,f,4); reg('brazier'+s,a,'wall',g)
    a=new(); q=rng('fg')
    for i in range(7):
        y=q.randrange(2,22); x=(q.randrange(T)+f*6)%T; l=q.randrange(8,16)
        for k in range(l): wpx_=(x+k)%T; a[y,wpx_]=(200,210,214,90 if 2<k<l-2 else 45); a[(y+1)%T,wpx_]=(200,210,214,60)
    reg('haze'+s,a,None,g)
    a=new(); q=rng('um')
    for i in range(16):
        x=q.randrange(2,22); y=(q.randrange(T)-f*6)%T; c=R['umbra'][q.choice((3,4,4,5))]; px(a,x,y,c,200);px(a,x,(y+1)%T,c,120);px(a,x,(y+2)%T,c,60)
    reg('umbra_shimmer'+s,a,None,g)
a=new(); fill(a,11,7,12,19,R['iron'][1]); fill(a,9,2,14,8,R['fire'][4]); fill(a,10,3,12,6,R['fire'][5]); fill(a,8,1,15,1,R['iron'][2]);fill(a,8,9,15,9,R['iron'][2]); fill(a,11,0,12,0,R['iron'][2]); reg('lantern',a,None,g)
a=new(1,2); shadow(a,12,44,6,3); fill(a,11,14,12,43,R['iron'][2]);fill(a,11,14,11,43,R['iron'][3]); fill(a,8,5,15,13,R['fire'][4]); fill(a,10,7,12,11,R['fire'][5]); frame(a,8,4,15,13,R['iron'][1]); fill(a,9,2,14,3,R['iron'][2]); fill(a,9,42,14,43,R['iron'][2]); reg('street_lantern',a,'wall',g)
def fogset(m,f):
    d=SD(m,9,1.8); a=new(); q=rng('fogt'); bd=[(q.uniform(0,6.28),q.choice((1,2)),q.choice((1,2,3))) for _ in range(4)]
    for y in range(T):
        for x in range(T):
            v=d[y,x]; n=sum(math.sin(2*math.pi*(kx*(x-f*6)/T+ky*y/T)+p) for p,kx,ky in bd)/4
            al=0 if v<2 else 26 if v<5 else 42 if v<8 else 54
            if al and n>.3: al+=26
            if al and ((v<3) or 4.4<v<5) and (x+y)%2: al=max(0,al-20)
            if al: a[y,x]=(196,208,214,al)
    return a
autoset('fog_field',fogset,None,4)
# shadow and light tiles
for nm,cond in(('s',lambda x,y:y<9),('e',lambda x,y:x<7),('se',lambda x,y:x<7 and y<9),('full',lambda x,y:True)):
    a=new()
    for y in range(T):
        for x in range(T):
            if cond(x,y): a[y,x]=(26,22,48,84)
    reg(f'shadows_{nm}',a,None,g)
# ===== Nexus dimension and bond =====
g='nexus'
for i in range(3):
    a=ground(R['void'],i,1,5); q=rng('st',i)
    for k in range(4): x,y=q.randrange(T),q.randrange(T); a[y,x,:3]=R['void'][5 if k else 4]
    reg(f'emptiness{i}',a,'wall',g)
autoset('nexus_island',cliffset(slabs(R['glow'],'ni',3,12),R['void'],10,.4,4,edge=R['glow']),'plain')
def thread(dirs,f):
    a=new(); G_=R['gold']
    pts={'n':(12,-1),'s':(12,24),'w':(-1,12),'e':(24,12),'ne':(24,-1),'sw':(-1,24),'nw':(-1,-1),'se':(24,24)}
    for d in dirs:
        x1,y1=pts[d]; 
        for t in range(0,49):
            u=t/48; x=12+(x1-12)*u; y=12+(y1-12)*u; wv=math.sin(u*math.pi)*1.5*math.sin(u*6.28+f*1.57); 
            if d in 'ns': x+=wv
            else: y+=wv
            for ox,oy in((1,0),(-1,0),(0,1),(0,-1)):
                X,Y=int(x)+ox,int(y)+oy
                if 0<=X<T and 0<=Y<T and a[Y,X,3]==0: a[Y,X]=(*G_[1],90)
            px(a,int(x),int(y),G_[5 if (t+f*12)%48<8 else 3])
    return a
for nm,d in(('h','we'),('v','ns'),('ne',['ne','sw']),('nw',['nw','se']),('end_w','w'),('end_e','e'),('end_n','n'),('end_s','s')):
    for f in range(4): reg(f'thread_{nm}'+('' if f==0 else f'~{f}'),thread(list(d) if isinstance(d,str) else d,f),None,g)
# ===== interface on the map =====
g='ui'
def rngtile(c,al=105):
    a=new(); a[...]=(*c[3],al); 
    for k in range(T): a[0,k]=a[k,0]=(*c[5],190); a[23,k]=a[k,23]=(*c[1],150)
    return a
for nm,c in(('movement','blue'),('attack','red'),('healing','green'),('danger','purple'),('lineup','ochre')): reg(f'ui_{nm}',rngtile(R[c]),None,g)
for f in range(2):
    a=new(); o=f
    for (cx,cy,sx,sy) in((0,0,1,1),(23,0,-1,1),(0,23,1,-1),(23,23,-1,-1)):
        for k in range(7):
            for th in range(2):
                px(a,cx+sx*(k+o),cy+sy*(th+o),R['cream'][5 if th==0 else 3]); px(a,cx+sx*(th+o),cy+sy*(k+o),R['cream'][5 if th==0 else 3])
        for k in range(8): 
            px(a,cx+sx*(k+o),cy+sy*(2+o),R['wood'][0]) if k>1 else None; px(a,cx+sx*(2+o),cy+sy*(k+o),R['wood'][0]) if k>1 else None
    reg('ui_cursor'+('' if f==0 else '~1'),a,None,g)
a=new(); frame(a,1,1,22,22,R['ochre'][3]); frame(a,2,2,21,21,R['ochre'][1]); fill(a,8,5,8,19,R['wood'][3]); fill(a,9,5,17,11,R['red'][3]); fill(a,9,5,17,6,R['red'][4]); reg('ui_target',a,None,g)
a=new(); frame(a,1,1,22,22,R['blue'][4]); [line(a,12,7+k*5-2,6,12+k*5-2,R['blue'][5]) or line(a,12,7+k*5-2,18,12+k*5-2,R['blue'][5]) for k in range(2)]; reg('ui_escape',a,None,g)
def arrow(d):
    a=new(); c=R['ochre']
    P={'h':[(0,9,23,14)],'v':[(9,0,14,23)],'ne':[(9,0,14,14),(9,9,23,14)],'nw':[(9,0,14,14),(0,9,14,14)],'se':[(9,9,14,23),(9,9,23,14)],'sw':[(9,9,14,23),(0,9,14,14)]}
    if d in P:
        for b in P[d]: fill(a,*b,c[4])
    else:
        body={'n':(9,10,14,23),'s':(9,0,14,13),'w':(10,9,23,14),'e':(0,9,13,14)}[d]; fill(a,*body,c[4])
        for k in range(10):
            if d=='n': fill(a,11-k,1+k,12+k,1+k,c[4])
            if d=='s': fill(a,11-k,22-k,12+k,22-k,c[4])
            if d=='w': fill(a,1+k,11-k,1+k,12+k,c[4])
            if d=='e': fill(a,22-k,11-k,22-k,12+k,c[4])
    outline(a,c[0]); return a
for d in('h','v','ne','nw','se','sw','n','s','w','e'): reg(f'ui_arrow_{d}',arrow(d),None,g)
if __name__=='__main__': print(len(REG),sum(r['img'].shape[0]*r['img'].shape[1]//576 for r in REG))

