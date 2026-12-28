"""Additions: Thysia floors, jetties, ships, boarding planks. Placed behind everything else in the atlas, so that older indices stay valid."""
from build import *
ADDITIONS=['thysia_ground','auto_jetty','auto_jetty_lengthwise','auto_ship','jetty_parts','ship_tips','single_tile']
g='thysia_ground'
R['sandstone']=ramp('6f4f45 93705a b48f6d c9a67f d9bb94 e8d1ad')
def flag(key,moss=0):
    """irregular sandstone slabs, calm enough for units to stand out"""
    r=R['sandstone']; a=new(); a[...,:3]=r[2]; a[...,3]=255; q=rng('ts',key)
    v=q.choice(((0,0,14,9),(0,0,10,9)))
    lay=[(0,0,v[2],9),(v[2],0,24-v[2],9),(0,9,8,8),(8,9,9,8),(17,9,7,8),(0,17,13,7),(13,17,11,7)]
    for x,y,w,h in lay:
        t=q.random(); c=r[3] if t<.72 else tuple((np.array(r[3])*.6+np.array(r[4])*.4).astype(int)) if t<.88 else tuple((np.array(r[3])*.65+np.array(r[2])*.35).astype(int))
        fill(a,x,y,x+w-2,y+h-2,c); fill(a,x,y,x+w-3,y,r[4]); px(a,x,y,r[3]); px(a,x+w-2,y+h-2,r[2])
        if q.random()<.3: fill(a,x+2,y+3,x+4,y+3,r[2])
    return a
for i in range(6): reg(f'thysia_floor{i}',flag(i),'plain',g)
a=flag('b'); fill(a,0,7,23,16,R['marble'][4]); fill(a,0,7,23,7,R['sandstone'][1]); fill(a,0,16,23,16,R['sandstone'][1])
for x in range(24):
    for y in range(9,15):
        if abs((x%8)-3.5)+abs(y-11.5)<3.6: px(a,x,y,R['blue'][3 if y<12 else 2])
reg('thysia_trim_h',a,'plain',g); reg('thysia_trim_v',np.transpose(a,(1,0,2)).copy(),'plain',g)
# --- jetties: one connected autotile, corners and branches run through
def pier(lengthwise):
    w=R['plank']; tx=planks(w,('st',lengthwise),3,lengthwise)
    def fn(m,f):
        a=new(); d=SD(m,1,0); s=not m&S; bot=15 if s else 23
        for y in range(T):
            for x in range(T):
                if y<=bot: a[y,x]=tx[y,x]
        if s:
            fill(a,0,12,23,14,w[4]); fill(a,0,12,23,12,w[5]); fill(a,0,15,23,15,w[1]); fill(a,0,16,23,18,w[2]); fill(a,0,18,23,18,w[0])
            for y in range(19,24): 
                for x in range(T): a[y,x]=(18,30,50,110 if y<22 else 60)
            for x0 in(3,17): 
                fill(a,x0,16,x0+3,22,w[2]); fill(a,x0,16,x0,22,w[4]); fill(a,x0+3,16,x0+3,22,w[0]); fill(a,x0-1,23,x0+4,23,R['sea'][4])
        end=14 if s else 23
        if not m&W_: fill(a,0,0,2,end,w[4]); fill(a,0,0,0,end,w[5]); fill(a,3,0,3,end-(2 if s else 0),w[1])
        if not m&E_: fill(a,21,0,23,end,w[4]); fill(a,21,0,21,end,w[5]); fill(a,20,0,20,end-(2 if s else 0),w[1]); fill(a,23,0,23,end,w[2])
        if not m&N: fill(a,0,0,23,2,w[4]); fill(a,0,0,23,0,w[5]); fill(a,0,3,23,3,w[1])
        # inner corners: the edge beams run around the corner
        for (p,q_,di,x0,y0) in((N,W_,NW,0,0),(N,E_,NE,21,0),(S,W_,SW,0,21),(S,E_,SE,21,21)):
            if m&p and m&q_ and not m&di:
                if di in(NW,NE): fill(a,x0,0,x0+2,2,w[4]); fill(a,x0,0,x0+2,0,w[5])
                else: fill(a,x0,12,x0+2,23,w[4]) if 0 else fill(a,x0,21,x0+2,23,w[4])
        # posts on the outer corners
        for (p,q_,x0,y0) in((N,W_,0,0),(N,E_,19,0),(S,W_,0,10),(S,E_,19,10)):
            if not m&p and not m&q_: fill(a,x0,y0,x0+4,y0+5,w[2]); fill(a,x0,y0,x0+4,y0+2,w[5]); fill(a,x0+4,y0+3,x0+4,y0+5,w[0]); fill(a,x0+1,y0+1,x0+3,y0+1,w[3]); fill(a,x0,y0+5,x0+4,y0+5,w[0])
        return a
    return fn
autoset('jetty',pier(False),'plain'); autoset('jetty_lengthwise',pier(True),'plain')
# --- ship: a deck of any size with an angular bow and stern
def shipdeck(m,f):
    w=R['plank']; a=planks(w,'sd',3)
    if not m&N:
        fill(a,0,0,23,2,w[5]); fill(a,0,3,23,5,w[2]); fill(a,0,6,23,6,w[0])
        for x in(3,11,19): fill(a,x,3,x+1,5,w[4])
    if not m&W_: y0=0; fill(a,0,y0,3,23,w[4]); fill(a,0,y0,0,23,w[5]); fill(a,4,7 if not m&N else 0,4,23,w[0])
    if not m&E_: fill(a,20,0,23,23,w[4]); fill(a,20,0,20,23,w[5]); fill(a,23,0,23,23,w[2]); fill(a,19,7 if not m&N else 0,19,23,w[1])
    if not m&S: fill(a,0,20,23,22,w[4]); fill(a,0,20,23,20,w[5]); fill(a,4 if not m&W_ else 0,19,19 if not m&E_ else 23,19,w[1]); fill(a,0,23,23,23,w[2])
    for (p,q_,di,x0,y0) in((N,W_,NW,0,0),(N,E_,NE,18,0),(S,W_,SW,0,17),(S,E_,SE,18,17)):
        if m&p and m&q_ and not m&di: fill(a,x0,y0,x0+5,y0+6,w[3]); fill(a,x0,y0,x0+5,y0+3,w[5]); fill(a,x0+1,y0+1,x0+4,y0+2,w[4]); fill(a,x0,y0+6,x0+5,y0+6,w[0])
    for (p,q_,x0,y0) in((N,W_,0,0),(N,E_,18,0),(S,W_,0,17),(S,E_,18,17)):
        if not m&p and not m&q_: fill(a,x0,y0,x0+5,y0+6,w[3]); fill(a,x0,y0,x0+5,y0+3,w[5]); fill(a,x0+1,y0+1,x0+4,y0+2,w[4]); fill(a,x0,y0+6,x0+5,y0+6,w[0])
    return a
autoset('ship',shipdeck,'plain')
g='jetty_parts'
def side(e,port=False):
    a=new(); w=R['plank']
    for y in range(0,20): fill(a,0,y,23,y,w[[3,2,2,2,1][y%5]])
    fill(a,0,0,23,0,w[0]); fill(a,0,1,23,2,w[4]); fill(a,0,3,23,3,w[1]); fill(a,0,16,23,17,R['wood'][0]); fill(a,0,20,23,20,R['wood'][0]); 
    for x in range(T): px(a,x,21,R['sea'][5 if x%7<5 else 4]); px(a,x,22,R['sea'][4 if x%5<3 else 3]); a[23,x]=(18,30,50,90)
    if port: fill(a,8,7,15,12,H('17131d')); frame(a,7,6,16,13,w[4]); fill(a,7,13,16,13,w[1])
    if e=='l': fill(a,0,0,3,20,w[4]); fill(a,0,0,0,20,w[5]); fill(a,4,0,4,20,w[0])
    if e=='r': fill(a,20,0,23,20,w[2]); fill(a,20,0,20,20,w[4]); fill(a,23,0,23,20,w[0])
    return a
reg('hull_side_l',side('l'),'water',g); reg('hull_side_m',side('m'),'water',g); reg('hull_side_porthole',side('m',True),'water',g); reg('hull_side_r',side('r'),'water',g)
def sill(d):
    """threshold: from the jetty onto solid ground"""
    a=new(); w=R['plank']; fill(a,0,0,23,3,w[4]); fill(a,0,0,23,0,w[5]); fill(a,0,4,23,4,w[1])
    for x in(2,10,18): fill(a,x,1,x+1,2,R['iron'][2])
    for x in range(T): a[5,x]=(24,20,40,70)
    return np.rot90(a,{'n':0,'w':1,'s':2,'e':3}[d]).copy()
for d in 'nwse': reg(f'jetty_threshold_{d}',sill(d),'plain',g)
def corridor(p,h=False):
    """boarding plank: narrow, its ends rest on the deck"""
    a=new(); w=R['plank']; y0,y1=(8,23) if p=='start' else (0,15) if p=='end' else (0,23)
    for y in range(y0,y1+1):
        for x in range(19,22): a[y,x]=(18,22,40,95)
    for i,x0 in enumerate((4,9,14)): fill(a,x0,y0,x0+4,y1,w[4 if i==0 else 3]); fill(a,x0,y0,x0,y1,w[5]); fill(a,x0+4,y0,x0+4,y1,w[1])
    for y in range(3,24,8):
        if y0<=y and y+2<=y1: fill(a,3,y,19,y+1,w[2]); fill(a,3,y,19,y,w[5]); fill(a,3,y+2,19,y+2,w[0])
    if p=='start': fill(a,4,8,18,8,w[5]); fill(a,4,7,18,7,w[0])
    if p=='end': fill(a,4,15,18,15,w[1]); fill(a,4,16,18,16,(24,20,40),130)
    return np.transpose(a,(1,0,2)).copy() if h else a
for p in('start','middle','end'): reg(f'plank_v_{p}',corridor(p),'plain',g); reg(f'plank_h_{p}',corridor(p,True),'plain',g)
g='ship_tips'
STEPS={3:(1,3),4:(2,2,4),5:(1,3,5)}   # deck height per column, from the tip to the hull
def steps(left,rows):
    """Bow/stern tapers cell by cell, assembled from the autotile 'ship' and the hull side"""
    hs=STEPS[rows]; W=len(hs); im=new(W,rows+1); C=set(); tm=[['water']*W for _ in range(rows+1)]
    for i,hh in enumerate(hs):
        x=i if left else W-1-i; t=(rows-hh)//2; C|={(x,y) for y in range(t,t+hh)}
    torso={(W if left else -1,y) for y in range(rows)}
    for (x,y) in C:
        m=sum(b for b,dx,dy in((N,0,-1),(NE,1,-1),(E_,1,0),(SE,1,1),(S,0,1),(SW,-1,1),(W_,-1,0),(NW,-1,-1)) if (x+dx,y+dy) in C|torso)
        over(im,REG[NAMES[AUTO['ship'][canon(m)]]]['img'],x*T,y*T); tm[y][x]='plain'
        if (x,y+1) not in C:
            outer=(x-1 if left else x+1,y) not in C
            over(im,REG[NAMES['hull_side_'+(('l' if left else 'r') if outer else 'm')]]['img'],x*T,(y+1)*T)
    return im,tm
for rows in(3,4,5):
    for nm,l in(('left',True),('right',False)):
        im,tm=steps(l,rows); reg(f'ship_tip_{nm}_{rows}',im,'water',g); REG[NAMES[f'ship_tip_{nm}_{rows}']]['tm']=tm
        if rows==4: r=REG[NAMES['prow_'+nm]]; r['img']=im; r['tm']=tm
# --- objects of one tile, for battle maps where every cell has to say on its own whether it can be entered
g='single_tile'
def small_tree(key):
    a=new(); q=rng('small_tree',key); w=R['wood']; shadow(a,12,21,8,2)
    fill(a,10,15,13,21,w[2]); fill(a,10,15,10,21,w[3]); fill(a,13,15,13,21,w[1])
    bl=[(12,8,7.5),(7,10,5),(17,10,5),(9.5,5.5,5),(14.5,5.5,5),(12,13,5)]
    foliage(a,[(x+q.uniform(-.8,.8),y+q.uniform(-.6,.6),z) for x,y,z in bl],R['leaf'],('small_tree',key)); return a
for i in range(3): reg(f'tree_small{i}',small_tree(i),'tree',g)
def small_well():
    a=new(); s=R['stone']; shadow(a,12,20,11,3)
    for y in range(3,22):
        for x in range(1,23):
            top=((x-11.5)/10.5)**2+((y-9)/6)**2; side=((x-11.5)/10.5)**2+((y-15)/6)**2
            if top<=1: px(a,x,y,s[4 if y<9 else 3] if top>.55 else R['water'][1 if y<8 else 2])
            elif y>=9 and side<=1: px(a,x,y,s[1] if y%4==0 or (x+(y//4)*3)%6==0 else s[3 if x<12 else 2])
    outline(a,s[0]); return a
reg('well_small',small_well(),'water',g)
