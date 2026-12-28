"""Map sprites: about 3 heads tall, dark coloured outline, muted colours, lit from the upper left.
Rows: 0 idle, 1 walk down, 2 walk diagonally left (right = mirrored), 3 walk up. 4 frames each."""
from lib import *
OUT=H('241b28')
R['hbrown']=ramp('2b1d1c 4a3026 6b4732 8a6142 a87e56 c49d72'); R['hdbrown']=ramp('1f1718 35241f 4c342a 654737 7f5c46 9a7559')
R['hblack']=ramp('131219 211f2a 33303e 484556 636074 827f92'); R['hblond']=ramp('6e4f2b 9a7439 c39a4e dcb869 ecd18c f7e6b5')
R['horange']=ramp('4f2617 7c3d1f a4562c c2733c d8935a e8b283'); R['hgray']=ramp('4c4c58 6c6e79 8f9199 b0b2b6 cccfce e4e5e0')
R['skinb']=ramp('5a3530 86543f b37a57 cf9b72 e2b78d f0d0ab'); R['skind']=ramp('3f2622 643e30 8a5a42 a97555 c08e6b d3a886'); R['skinl']=ramp('7a4a44 ab7162 d9a48a f0c7a9 f8dcc4 fdeee0')
R['navy']=ramp('12182e 1c2745 293963 3a5084 5570a2 7f98bd'); R['crimson']=ramp('30131c 521c28 7a2733 9d3b42 bb5a58 d3857a'); R['bloodred']=ramp('3a1016 6b1720 9c2228 bf3a34 d75d4c e88d72')
R['silver']=ramp('3a4152 5a6478 8290a3 aab6c3 ccd5da eef2f1'); R['blackarm']=ramp('0f0f16 1a1b25 292b38 3c3f4e 565a6a 7b8090'); R['leather']=ramp('2c1d1a 472f26 674536 855d46 a2785a bd9773')
R['lightblue']=ramp('34506e 4d7093 6c93b4 8fb3cd b2cfde d5e5ea'); R['white']=ramp('6b6878 9491a0 bcb9c0 d9d6d6 ebe9e4 faf8f1'); R['forest']=ramp('16261f 233b2e 34543d 4a6d4c 678a60 8aa67c')
def S(**k):
    d=dict(hair='short',hc='hbrown',skin='skin',top='navy',arm=None,pants='blackarm',boots='leather',belt='leather',cape=None,beard=0,w=None,head=None,robe=0,fem=0,broad=0,pads=None,apron=None,ribbon=None,mount=None,mc=None,skirt=0,chain=0,trim=None,collar=None); d.update(k); return d
def bar(a,x0,y0,x1,y1,r,base=3):
    """area lit on the left, shaded on the right"""
    for x in range(x0,x1+1):
        c=base+1 if x==x0 and x1-x0>1 else base-1 if x>=x1-(1 if x1-x0>4 else 0) else base
        fill(a,x,y0,x,y1,r[max(0,min(5,c))])
def weapon(a,k,hx,hy,d,back=False):
    s=R['silver'];w=R['wood']; m=-1
    if k is None: return
    if k in('sword','blade'):
        L=9 if k=='sword' else 11
        for i in range(L): px(a,hx-1-i//2,hy+1-0-i if d=='u' else hy-i,s[5]); px(a,hx-i//2,hy-i,s[3])
        fill(a,hx-1,hy,hx+1,hy,R['ochre'][3]); px(a,hx,hy+1,w[3]);px(a,hx,hy+2,w[2])
    if k=='greatsword':
        for i in range(12): fill(a,hx-1-i//2,hy-i,hx+1-i//2,hy-i,s[3]); px(a,hx-1-i//2,hy-i,s[5]); px(a,hx+1-i//2,hy-i,s[1])
        fill(a,hx-2,hy,hx+2,hy,R['iron'][3]); fill(a,hx,hy+1,hx,hy+3,w[3])
    if k=='lance':
        fill(a,hx,hy-14,hx,hy+7,w[4]); fill(a,hx+1,hy-12,hx+1,hy+7,w[2]); 
        for i in range(5): fill(a,hx-(1 if 0<i<4 else 0),hy-19+i,hx+(1 if 0<i<4 else 0),hy-19+i,s[5]); px(a,hx+1,hy-19+i,s[3])
    if k=='axe':
        fill(a,hx,hy-10,hx,hy+4,w[4]); fill(a,hx+1,hy-10,hx+1,hy+4,w[2]); fill(a,hx-4,hy-10,hx-1,hy-6,s[4]); fill(a,hx-5,hy-11,hx-5,hy-5,s[5]); fill(a,hx-1,hy-10,hx-1,hy-6,s[2])
    if k=='bow':
        for i in range(-8,9): x=hx-3+round((i*i)/20); px(a,x,hy+i,w[4]); px(a,x+1,hy+i,w[2])
        fill(a,hx+1,hy-7,hx+1,hy+7,R['cream'][4])
    if k=='knife':     # short and slanted outwards, to stand out from the forearm and the sword
        g=1 if d=='u' else -1; i_=R['iron']; e=R['leather']
        for i in range(5):                                   # bright spine, bellied edge, point
            x,y=hx+g*(3+i),hy-1-(i*2)//3; px(a,x,y,s[5]); i<4 and px(a,x,y+1,s[4 if i<3 else 3]); 0<i<3 and px(a,x,y+2,s[2])
        fill(a,hx+g*2,hy-3,hx+g*2,hy+2,i_[1]); px(a,hx+g*2,hy-2,i_[3])
        px(a,hx-g,hy+1,e[4]); px(a,hx-g*2,hy+2,e[3]); px(a,hx-g*2,hy+1,e[4])
    if k=='knife_r':   # steeper in the saddle, clear of the horse's neck
        i_=R['iron']
        for i in range(7): x=hx-1-i//2; px(a,x,hy-3-i,s[5]); i<6 and px(a,x+1,hy-3-i,s[3])
        fill(a,hx-2,hy-2,hx+2,hy-2,i_[4]); px(a,hx,hy+2,R['leather'][3])
    if k=='staff':
        fill(a,hx,hy-12,hx,hy+7,w[4]); fill(a,hx+1,hy-11,hx+1,hy+7,w[2]); fill(a,hx-2,hy-15,hx+3,hy-15,R['ochre'][4]); fill(a,hx-2,hy-14,hx-2,hy-12,R['ochre'][3]); fill(a,hx+3,hy-14,hx+3,hy-12,R['ochre'][2]); fill(a,hx,hy-14,hx+1,hy-13,R['cold'][5])
    if k=='battle_staff': fill(a,hx,hy-12,hx,hy+8,w[5]); fill(a,hx+1,hy-12,hx+1,hy+8,w[2]); fill(a,hx,hy-12,hx+1,hy-11,s[4]);fill(a,hx,hy+7,hx+1,hy+8,s[3])
    if k.startswith('tome'):
        c=R[k.split(':')[1]]; fill(a,hx-3,hy-3,hx+1,hy+2,c[3]); fill(a,hx-3,hy-3,hx-3,hy+2,c[1]); fill(a,hx-2,hy+2,hx+1,hy+2,R['cream'][5]); px(a,hx-1,hy-1,c[5]);px(a,hx,hy,c[5])
    if k=='gauntlet': fill(a,hx-1,hy-1,hx+1,hy+1,R['iron'][3]); px(a,hx-1,hy-1,R['iron'][5]); fill(a,hx-1,hy-3,hx+1,hy-3,s[4])
    if k=='hammer': fill(a,hx,hy-8,hx+1,hy+3,w[3]); fill(a,hx-3,hy-11,hx+3,hy-8,R['iron'][3]); fill(a,hx-3,hy-11,hx+3,hy-11,R['iron'][5])
    if k=='shield': pass
def hairf(a,s,cx,y,d):
    """y = Parting"""
    h=R[s['hc']]; st=s['hair']; k=s['head']
    def H_(x0,y0,x1,y1,c): fill(a,cx+x0,y+y0,cx+x1,y+y1,h[c])
    if k=='great_helm':
        m=R[s['arm'] or 'iron']; 
        for i in range(10): hw=[3,4,5,5,5,5,5,5,4,3][i]; bar(a,cx-hw,y+i,cx+hw-1,y+i,m,3)
        if d!='u': fill(a,cx-4 if d=='d' else cx-5,y+5,cx+3 if d=='d' else cx,y+5,OUT); fill(a,cx-1,y+3,cx-1,y+8,m[4]); 
        fill(a,cx-1,y-2,cx,y,R[s['trim']][3] if s['trim'] else m[4]); return
    if k=='hood':
        c=R[s['cape'] or s['top']]
        for i in range(12): 
            hw=[2,4,5,6,6,6,6,6,6,6,5,5][i]; bar(a,cx-hw,y-1+i,cx+hw-1,y-1+i,c,3)
        if d=='d': fill(a,cx-4,y+3,cx+3,y+8,c[0]); fill(a,cx-3,y+4,cx+2,y+8,R[s['skin']][2]); fill(a,cx-3,y+4,cx+2,y+5,R[s['skin']][0]); px(a,cx-3,y+6,OUT);px(a,cx+2,y+6,OUT)
        if d=='l': fill(a,cx-6,y+3,cx-3,y+8,c[0]); fill(a,cx-5,y+5,cx-4,y+8,R[s['skin']][2]); px(a,cx-5,y+6,OUT)
        return
    if d=='u':
        for i in range(9): hw=[3,4,5,5,5,5,5,4,3][i]; bar(a,cx-hw,y+i,cx+hw-1,y+i,h,2)
        H_(-3,0,0,0,4);H_(-4,1,-1,1,4);H_(-4,2,-2,2,3)
    elif d=='d':
        H_(-3,0,2,0,3);H_(-4,1,3,1,3);H_(-5,2,4,3,3);H_(-5,4,-4,6,3);H_(4,2,4,6,1);H_(3,4,3,5,2);H_(-3,0,0,0,5);H_(-4,1,-1,1,4);H_(-5,2,-3,2,4);H_(-3,3,2,3,2);H_(2,1,3,2,2)
    else:
        H_(-3,0,3,0,3);H_(-4,1,4,1,3);H_(-5,2,5,3,3);H_(1,3,5,7,2);H_(4,2,5,7,1);H_(-3,0,1,0,5);H_(-4,1,0,1,4);H_(-5,3,-4,4,3)
    long_=st in('long','wavy','plait','curly')
    if st in('spikes','forward'):
        for x,hh in((-4,1),(-2,2),(0,2),(2,1)): px(a,cx+x,y-1,h[4]); 
        if st=='spikes': [px(a,cx+x,y-2,h[3]) for x in(-2,1)]; px(a,cx+5 if d!='l' else cx+6,y+2,h[2]); px(a,cx-6,y+3,h[3])
        elif d!='u': H_(-3,3,-1,4,4)
    if st=='parting' and d=='d': H_(-1,4,2,4,3); px(a,cx-2,y+1,h[1]);px(a,cx-2,y+2,h[1])
    if st=='medium':
        H_(-6,4,-5,8,3); H_(4,4,5,8,1) if d!='l' else H_(3,5,6,9,2)
    if st=='side' and d=='d': H_(-5,4,-2,5,3); H_(-6,3,-5,8,3); H_(4,4,4,7,1)
    if long_:
        L=13 if st!='plait' else 9
        if d=='d': H_(-6,3,-5,L,3);H_(4,3,5,L,1);px(a,cx-6,y+4,h[4]);px(a,cx-5,y+L+1,h[2]);px(a,cx+4,y+L+1,h[1])
        elif d=='u': bar(a,cx-5,y+7,cx+4,y+L+1,h,2); H_(-3,8,-3,L,3);H_(1,8,1,L,1)
        else: H_(2,4,6,L,2);H_(5,4,6,L,1);H_(2,5,2,L-1,3);px(a,cx+4,y+L+1,h[1])
        if st in('wavy','curly'):
            for i in range(3,L,3): px(a,cx-7 if d!='l' else cx+7,y+i,h[3]); px(a,cx+6 if d!='l' else cx+7,y+i+1,h[1])
    if st=='curly': [px(a,cx+x,y-1+(x%2),h[4]) for x in(-3,-1,1,3)]
    if st=='ponytail':
        rb=R[s['ribbon'] or 'red']
        if d=='d': H_(1,-3,4,-1,3); H_(4,-2,6,5,2); H_(5,6,6,9,1); fill(a,cx+1,y-1,cx+2,y,rb[3])
        elif d=='u': H_(-2,-2,1,0,3); H_(-1,1,1,13,3); H_(1,1,1,13,1); H_(-1,2,-1,10,4); fill(a,cx-2,y,cx+1,y+1,rb[3])
        else: H_(3,-2,6,0,3); H_(6,0,8,7,2); H_(7,7,9,11,1); fill(a,cx+3,y,cx+4,y+1,rb[3])
    if st=='bun': 
        H_(-2,-3,1,-1,3);H_(-2,-3,-1,-3,4)
        if d=='d': H_(-6,4,-6,8,3);H_(5,4,5,8,1)
    if st=='braid':
        if d=='d': H_(-6,3,-5,8,3);H_(3,8,5,15,2);[px(a,cx+4,y+i,h[4]) for i in range(8,15,2)]
        elif d=='u': [H_(-1,i,1,i,4 if i%2 else 2) for i in range(7,16)]
        else: H_(3,5,5,14,2);[px(a,cx+4,y+i,h[4]) for i in range(8,14,2)]
    if k=='captains_hat' or k=='hat':
        c=R['blackarm' if k=='captains_hat' else 'leather']; fill(a,cx-7,y+1,cx+6,y+2,c[3]); fill(a,cx-4,y-2,cx+3,y+1,c[2]); fill(a,cx-4,y-2,cx-1,y-2,c[4]); fill(a,cx-4,y+1,cx+3,y+1,R['ochre'][3] if k=='captains_hat' else c[1])
    if k=='shawl': c=R[s['trim'] or 'red']; bar(a,cx-5,y,cx+4,y+3,c,3); px(a,cx+5,y+3,c[2]);px(a,cx+6,y+4,c[2]); 
    if k=='helm': 
        c=R[s['arm'] or 'iron']; 
        for i in range(5): hw=[3,4,5,5,5][i]; bar(a,cx-hw,y-1+i,cx+hw-1,y-1+i,c,3)
        if d=='d': fill(a,cx-1,y+3,cx,y+5,c[3])
        fill(a,cx-5,y+4,cx-5,y+7,c[3]); fill(a,cx+4,y+4,cx+4,y+7,c[1])
    if k=='crown_silber': pass
def mixc(p,q,t): return tuple(int(x*(1-t)+y*t) for x,y in zip(p,q))
SHORT=('short','spikes','forward','parting','side')
def long_beard(b,s,cx,y,q):
    h=R[s['hc']]; o=0 if q else 1
    for i,(x0,x1) in enumerate(((-4,1),(-4,1),(-3,0),(-3,0),(-2,-1))):
        fill(b,cx+x0+o,y+9+i,cx+x1+o,y+9+i,h[4]); px(b,cx+x0+o,y+9+i,h[5]); px(b,cx+x1+o,y+9+i,h[2])
    fill(b,cx-1+o,y+10,cx-1+o,y+12,h[3])
def beardf(b,s,cx,y,d):
    """Draw the beard after the hair: another tone than the hair, ear and cheek stay clear,
    so that hair and beard do not merge into a ring"""
    k=s['beard']; h=R[s['hc']]; sk=R[s['skin']]; q=d=='q'
    def F(x0,y0,x1,y1,c): fill(b,cx+x0,y+y0,cx+x1,y+y1,c)
    l,r=(-5,2) if q else (-4,3)                       # edges of the face
    m0,m1=(-3,-2) if q else (-1,0)                    # mouth
    if s['hair'] in SHORT and s['head'] in(None,'shawl','hat'):
        if q: b[y+8,cx+3:cx+6]=0; b[y+7,cx+5]=0; F(3,5,3,7,sk[3]); px(b,cx+4,y+6,sk[2]); px(b,cx+3,y+6,sk[2]); px(b,cx+4,y+5,sk[3]); px(b,cx+4,y+7,sk[2])
        else: F(-5,5,-5,6,sk[3]); F(4,5,4,6,sk[2]); F(-4,5,-4,7,sk[4]); F(3,5,3,7,sk[3])
    if s['hair']=='medium' and k=='full' and s['head'] is None:      # longer hair ends at the ear, the beard stands clear
        if q: b[y+8:y+11,cx+3:cx+8]=0; b[y+7,cx+5:cx+8]=0; b[y+7:y+10,cx-7:cx-5]=0; F(3,6,3,8,sk[3]); px(b,cx+4,y+7,sk[2])
        else: b[y+7:y+10,cx-7:cx-4]=0; b[y+7:y+10,cx+4:cx+8]=0; F(-5,6,-5,7,sk[3]); F(4,6,4,7,sk[2])
    st=mixc(sk[2],h[2],.32); de=mixc(sk[2],h[2],.6); vo=mixc(h[4],sk[2],.42); vd=mixc(h[3],sk[1],.4)
    if k in('stubble','dense'):
        c=st if k=='stubble' else de
        F(l+1,9,r-1,9,c); px(b,cx+l,y+8,mixc(sk[3],c,.7)); px(b,cx+r,y+8,mixc(sk[3],c,.7)); px(b,cx+m0-1,y+8,mixc(sk[4],c,.45)); px(b,cx+m1+1,y+8,mixc(sk[4],c,.45))
        if k=='dense': F(m0-1,7,m1+1,7,mixc(sk[4],c,.5)); px(b,cx+l,y+8,c); px(b,cx+r,y+8,c)
        F(m0,8,m1,8,sk[1])
    if k=='chin':
        F(m0,9,m1,9,vd); F(m0-1,9,m0-1,9,mixc(sk[3],vd,.4)); F(m0,8,m1,8,sk[1]); 
    if k=='full':
        F(l,8,r,8,vo); F(l+1,9,r-1,9,vo); F(r-1,8,r,9,vd) ; F(m0-1,7,m1+1,7,vo); F(m0,8,m1,8,sk[1]); F(m0-1,10,m1+1,10,vd); px(b,cx+r,y+9,vd if not q else vd)
        b[y+9,cx+r]=b[y+9,cx+r] if q else 0
    if k=='long':                                    # long beard with a moustache, ear and cheek clear
        if q: b[y+8:y+11,cx+3:cx+8]=0; b[y+7,cx+5:cx+8]=0; F(3,5,3,7,sk[3]); px(b,cx+4,y+6,sk[2])
        else: b[y+7:y+10,cx-7:cx-4]=0; b[y+7:y+10,cx+4:cx+8]=0; F(-5,5,-5,6,sk[3]); F(4,5,4,6,sk[2])
        F(l,8,r-1,8,h[4]); long_beard(b,s,cx,y,q); F(m0-1,7,m1+1,7,h[5]); px(b,cx+m0-2,y+8,h[5]); px(b,cx+m1+2,y+8,h[5]); F(m0,8,m1,8,sk[1])
    if k=='moustache':
        F(m0-2,7,m1+2,7,h[5]); px(b,cx+m0-2,y+8,h[4]); px(b,cx+m1+2,y+8,h[3]); F(m0,8,m1,8,sk[1])
def person(s,d,anim,f,cx=16,foot=29,mounted=False,size=32):
    a=np.zeros((size,size,4),np.uint8); sk=R[s['skin']]; top=R[s['top']]; pt=R[s['pants']]; bt=R[s['boots']]; ar=R[s['arm']] if s['arm'] else None
    walk=anim=='w'; ph=[1,0,-1,0][f] if walk else 0; bob=(0 if f%2==0 else -1) if walk else (0 if f<2 else 1)
    br=1 if s['broad'] else 0; hipy=foot-8; ty=foot-15+bob; hy=foot-25+bob+(1 if s.get('small') else 0)
    cp=R[s['cape']] if s['cape'] else None
    # cape behind
    if cp and d!='u':
        if d=='d': bar(a,cx-6-br,ty+1,cx+5+br,foot-3+ (f%2 if walk else 0),cp,2)
        else: 
            for y in range(ty+1,foot-2): fill(a,cx+1,y,cx+4+(y-ty)//5+(ph*(y-ty)//8 if walk else 0),y,cp[2 if (y%5) else 1])
    wk=s['w']; hand=(cx-6-br,ty+7)
    if d=='u' and not mounted: hand=(cx+6+br,ty+7)
    if d=='l': hand=(cx-3+ph*2,ty+7)
    if wk and d=='u': weapon(a,wk,*hand,d)
    # legs
    if not mounted:
        if s['robe']:
            for y in range(hipy-1,foot): hw=4+(y-hipy+1)//3; bar(a,cx-hw,y,cx+hw-1,y,top,3)
            fill(a,cx-1+ph,hipy,cx-1+ph,foot-1,top[1]); 
            if s['trim']: t=R[s['trim']]; fill(a,cx-6,foot-1,cx+5,foot-1,t[3])
            else: fill(a,cx-6,foot-1,cx+5,foot-1,top[1])
            fill(a,cx-3-ph,foot,cx-2-ph,foot,bt[2]);fill(a,cx+1+ph,foot,cx+2+ph,foot,bt[1])
        elif d=='l':
            for (o,sh) in((-ph*2,1),(ph*2,0)):
                x=cx-1+o; bar(a,x-1,hipy-1,x+2,foot-3,pt,2 if sh else 3); bar(a,x-1,foot-4,x+2,foot-1,bt,2 if sh else 3); fill(a,x-2,foot-1,x+2,foot,bt[1 if sh else 2])
        else:
            for i,x in enumerate((cx-4,cx+1)):
                up=1 if (ph==1 and i==0) or (ph==-1 and i==1) else 0
                bar(a,x,hipy-1,x+2,foot-4-up,pt,3 if i==0 else 2); bar(a,x,foot-4-up,x+2,foot-up,bt,3 if i==0 else 2); 
                if ar is not None and s['pads']: fill(a,x,foot-4-up,x+2,foot-3-up,ar[4]); 
        if s['skirt'] and not s['robe']:
            for y in range(hipy-1,foot-3-(1 if s['skirt']==2 else 0)): hw=4+(y-hipy+2)//2; bar(a,cx-min(hw,6),y,cx+min(hw,6)-1,y,R[s['under']] if s.get('under') else top,3)
    else:
        x=cx-3 if d=='l' else cx-5; bar(a,x,foot-8,x+3,foot-3,pt,3); bar(a,x,foot-3,x+3,foot,bt,3)
        if d!='l': bar(a,cx+2,foot-8,cx+5,foot-3,pt,2); bar(a,cx+2,foot-3,cx+5,foot,bt,2)
    # torso
    tb=ar if ar is not None else top
    if d=='l': x0,x1=cx-3-br,cx+2+br
    else: x0,x1=cx-4-br,cx+3+br
    bar(a,x0,ty,x1,hipy,tb,3)
    if ar is not None: 
        fill(a,x0+1,ty+3,x1-1,ty+3,tb[4]); fill(a,x0,ty+5,x1,ty+5,tb[1]); fill(a,x0,hipy-1,x1,hipy,top[2]); 
        if s['trim'] and d=='d': fill(a,cx-1,ty+1,cx,ty+4,R[s['trim']][3])
    elif d=='d':
        if s.get('jacket'): j=R[s['jacket']]; fill(a,x0,ty,x0+1,hipy,j[3]); fill(a,x1-1,ty,x1,hipy,j[1]); fill(a,x0+2,ty,x0+2,ty+3,j[2]); fill(a,x1-2,ty,x1-2,ty+3,j[2])
        else: fill(a,cx,ty+1,cx,hipy-2,top[2])
        if s['chain']: fill(a,cx-2,ty,cx+1,ty+1,R['iron'][4]); px(a,cx-1,ty+1,R['iron'][2]);px(a,cx+1,ty,R['iron'][2])
        if s['collar']: fill(a,cx-2,ty,cx+1,ty,R[s['collar']][4]); px(a,cx-1,ty+1,R[s['collar']][4]);px(a,cx,ty+1,R[s['collar']][3])
        if s['trim'] and s['robe']: fill(a,cx-1,ty+1,cx,foot-1,R[s['trim']][3])
    elif s.get('jacket'): bar(a,x0,ty,x1,hipy,R[s['jacket']],3)
    if s['apron'] and d!='u': bar(a,x0+1,ty+2,x1-1,foot-4,R[s['apron']],3)
    if not s['robe'] or not s['trim']: fill(a,x0,hipy-1,x1,hipy-1,R[s['belt']][3]); 
    if d=='d' and not s['robe']: px(a,cx,hipy-1,R['silver'][5]); px(a,cx-1,hipy-1,R['silver'][4])
    # cape from behind
    if cp and d=='u': bar(a,cx-5-br,ty,cx+4+br,foot-3+(f%2 if walk else 0),cp,3); fill(a,cx-1,ty+3,cx-1,foot-4,cp[1]); fill(a,cx+2,ty+5,cx+2,foot-4,cp[1])
    # arms
    slv=ar if ar is not None else R[s['jacket']] if s.get('jacket') else top
    sw=ph
    if d=='l':
        x=cx-2+sw*1; bar(a,x,ty+1,x+2,ty+6,slv,2); fill(a,x-1+sw,ty+6,x+1+sw,ty+7,sk[3])
        if s['pads']: bar(a,cx-3,ty-1,cx+2,ty+2,R[s['pads']],3); fill(a,cx-3,ty-1,cx,ty-1,R[s['pads']][5])
    else:
        lw=(cp is not None and d=='u')
        for i,(x,o) in enumerate(((cx-7-br,sw),(cx+4+br,-sw))):
            if lw: continue
            bar(a,x,ty+1,x+2,ty+6+(o>0),slv,3 if i==0 else 2); 
            if s.get('hs'): fill(a,x,ty+5,x+2,ty+6,R[s['hs']][3 if i==0 else 2])
            fill(a,x,ty+7+(o>0),x+2,ty+8+(o>0)-1,sk[3 if i==0 else 2])
        if s['pads']:
            p=R[s['pads']]; bar(a,cx-7-br,ty-1,cx-4-br,ty+2,p,3); bar(a,cx+3+br,ty-1,cx+6+br,ty+2,p,2); fill(a,cx-7-br,ty-1,cx-5-br,ty-1,p[5])
            if s.get('padtrim'): fill(a,cx-7-br,ty+2,cx-4-br,ty+2,R[s['padtrim']][3]); fill(a,cx+3+br,ty+2,cx+6+br,ty+2,R[s['padtrim']][2])
    # head
    ho=0
    if d!='u':
        fill(a,cx-2,ty-1,cx+1,ty,sk[2])
        if d=='d':
            fill(a,cx-4,hy+3,cx+3,hy+8,sk[4]); fill(a,cx-3,hy+9,cx+2,hy+9,sk[3]); fill(a,cx+3,hy+3,cx+3,hy+8,sk[3]); fill(a,cx-3,hy+4,cx+2,hy+4,sk[3])
            for x in(cx-3,cx+2): fill(a,x,hy+5,x,hy+6,OUT); 
            px(a,cx-2,hy+5,R['white'][5]);px(a,cx+1,hy+5,R['white'][5])
            fill(a,cx-1,hy+8,cx,hy+8,sk[2])
        else:
            fill(a,cx-4,hy+3,cx+2,hy+8,sk[4]); fill(a,cx-3,hy+9,cx+1,hy+9,sk[3]); px(a,cx-5,hy+7,sk[4]); fill(a,cx-3,hy+5,cx-3,hy+6,OUT); fill(a,cx+1,hy+5,cx+1,hy+7,sk[2])
    hairf(a,s,cx,hy,d)
    if s['beard'] and d=='d': beardf(a,s,cx,hy,'d')
    if s.get('crystal') and d=='d': px(a,cx,ty+2,R['ochre'][4]);px(a,cx-1,ty+2,R['ochre'][5])
    if s.get('shield'):
        c=R[s['shield']]
        if d=='d': bar(a,cx+3+br,ty+3,cx+9+br,ty+11,c,3); fill(a,cx+4+br,ty+12,cx+8+br,ty+12,c[2]); fill(a,cx+5+br,ty+13,cx+7+br,ty+13,c[1]); fill(a,cx+6+br,ty+4,cx+6+br,ty+11,R['ochre'][3]); fill(a,cx+4+br,ty+7,cx+8+br,ty+7,R['ochre'][3])
    if wk and d!='u': weapon(a,wk,*hand,d); fill(a,hand[0]-1,hand[1],hand[0]+1,hand[1]+1,sk[3] if ar is None else ar[2])
    return a
exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'mounts.py'),encoding='utf-8').read())
exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'diagonal.py'),encoding='utf-8').read())
exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'compact.py'),encoding='utf-8').read())
def beast(d,anim,f):
    a=np.zeros((48,48,4),np.uint8); r=R['umbra']; dk=[H('0b0a12'),H('16131f'),H('231d31'),H('342b47'),H('4c3f66'),H('6f5c92')]; g=42; bob=[0,0,1,1][f] if anim!='w' else [0,-2,-1,0][f]; y=g-15+bob
    if d=='l':
        st=[4,1,-3,0][f] if anim=='w' else 0
        for (x,o,sh) in((13,-st,1),(31,st,1),(11,st,0),(29,-st,0)):
            for k in range(11): fill(a,x+o*k//10,y+6+k,x+3+o*k//10,y+6+k,dk[1 if sh else 2])
            fill(a,x+o-2,g+1+bob*0,x+o+3,g+2,dk[3 if not sh else 1])
        for yy in range(12):
            hw=int(13*math.sqrt(max(0,1-((yy-5.5)/6.5)**2)))
            for x in range(-hw,hw+1): px(a,24+x,y-1+yy-(2 if x<-4 else 0),dk[4 if yy<2 else 3 if yy<5 else 2 if yy<9 else 1])
        for i in range(7): x=14+i*3; fill(a,x,y-6+abs(i-2),x+1,y-1,dk[4]); px(a,x,y-7+abs(i-2),dk[5])
        for i in range(12): fill(a,36+i//1,y+1-i//2,37+i,y+3-i//2,dk[3 if i<8 else 2])
        fill(a,5,y-5,14,y+3,dk[3]); fill(a,1,y-1,8,y+3,dk[3]); fill(a,1,y-1,8,y-1,dk[4]); fill(a,2,y+4,9,y+5,dk[1]); [px(a,x,y+4,R['cream'][4]) for x in(2,4,6)]; fill(a,10,y-9,12,y-5,dk[4]); fill(a,13,y-8,14,y-5,dk[2]); fill(a,6,y-2,8,y-1,r[5]); px(a,6,y-2,H('e8d6ff'))
        for (x,yy) in((20,3),(24,5),(28,3),(22,7)): px(a,x,y+yy,r[4]); px(a,x+1,y+yy,r[3])
    else:
        for i,x in enumerate((15,29)): u=2 if anim=='w' and f==(1 if i==0 else 3) else 0; bar(a,x,y+4,x+4,g-u,dk,2 if d=='d' else 1); fill(a,x-1,g-u,x+4,g+1-u,dk[3])
        for yy in range(15): hw=int(10*math.sqrt(max(0,1-((yy-7)/8)**2))); bar(a,24-hw,y-3+yy,23+hw,y-3+yy,dk,3)
        for i in range(5): x=16+i*4; fill(a,x,y-7+abs(i-2),x+1,y-2,dk[4])
        if d=='d':
            bar(a,18,y-1,29,y+7,dk,3); bar(a,20,y+7,27,y+11,dk,3); fill(a,17,y-5,19,y,dk[4]);fill(a,28,y-5,30,y,dk[2]); fill(a,19,y+3,21,y+4,r[5]);fill(a,26,y+3,28,y+4,r[5]); [px(a,x,y+11,R['cream'][4]) for x in(21,23,26)]
        else: bar(a,22,y+3,25,y+13,dk,2)
    outline(a,H('07060c'))
    q=rng('bs',d,f)
    for i in range(9): x,yy=q.randrange(8,42),q.randrange(12,40); 
    for i in range(7):
        x=q.randrange(10,38); yy=y-10-q.randrange(0,8)+ (f*2)%5; px(a,x,yy,r[4],190); px(a,x,yy+1,r[3],110)
    return a
def golem(d,anim,f):
    a=np.zeros((48,48,4),np.uint8); r=R['cobble']; g=44; b=[0,0,1,1][f] if anim!='w' else [0,-1,0,-1][f]; y=g-34+b; ph=[1,0,-1,0][f] if anim=='w' else 0
    for i,x in enumerate((15,26)): bar(a,x,y+23,x+7,g-(ph==(1 if i==0 else -1))*2,r,3 if i==0 else 2); fill(a,x,y+26,x+7,y+26,r[1])
    bar(a,12,y+8,35,y+20,r,3); bar(a,15,y+20,32,y+24,r,2); fill(a,12,y+8,28,y+8,r[5]); fill(a,12,y+15,35,y+15,r[1]); fill(a,23,y+9,23,y+14,r[1])
    for i,x in enumerate((4,36)): o=ph*(1 if i==0 else -1); bar(a,x,y+7,x+7,y+14,r,4 if i==0 else 2); bar(a,x+1,y+15+o,x+6,y+22+o,r,3 if i==0 else 2); bar(a,x,y+23+o,x+7,y+29+o,r,3 if i==0 else 2); fill(a,x,y+14,x+7,y+14,r[1])
    bar(a,18,y-1,29,y+8,r,4); fill(a,18,y-1,26,y-1,r[5])
    if d!='u': 
        if d=='d': fill(a,20,y+3,21,y+4,R['glow'][5]);fill(a,26,y+3,27,y+4,R['glow'][5]); fill(a,21,y+11,26,y+13,R['glow'][4])
        else: fill(a,18,y+3,19,y+4,R['glow'][5])
    q=rng('gm'); 
    for i in range(14): x,yy=q.randrange(12,36),q.randrange(y+9,y+22); (a[yy,x,3] and px(a,x,yy,R['grass'][2+i%2]))
    outline(a,r[0]); return a
def wraith(d,anim,f):
    s=S(hair='short',hc='white',skin='glow',top='glow',robe=1,head='hood',cape='glow',w='lance',trim='white'); a=person(s,d,anim,f,cx=16,foot=28)
    a[27:]=0
    for x in range(8,25): 
        if (x+f)%3: a[26:28,x]=a[25,x]
    outline(a,R['glow'][0]); m=a[...,3]>0; a[m,3]=205; return a
def sheet_for(s):
    big=s.get('mount') or s.get('kind') in('beast','golem'); z=48 if big else 32; out=np.zeros((z*4,z*4,4),np.uint8)
    for ri,(an,d) in enumerate((('i','d'),('w','d'),('w','l'),('w','u'))):
        for f in range(4):
            k=s.get('kind')
            if ri in(0,2): d='q'   # idle and walking sideways: diagonal
            if k=='beast': a=beast_q(an,f) if d=='q' else beast(d,an,f)
            elif k=='golem': a=golem_q(an,f) if d=='q' else golem(d,an,f)
            elif k=='wraith': a=wraith_q(d,an,f)
            elif s.get('mount'): a=outline(mount_q(s,an,f) if d=='q' else quad(s,d,an,f),OUT)
            else: a=outline(person2(s,d,an,f),OUT)
            b=np.zeros((z,z,4),np.uint8); gy=29.5 if z==32 else 44.5; 
            shadow(b,z/2,gy,8 if z==32 else 13 if s.get('mount') else 15,2.6 if z==32 else 3.2 if s.get('mount') else 3.5,90); over(b,a); out[ri*z:ri*z+z,f*z:f*z+z]=b
    return out,z
P={ # playable figures, looks after wiki/story/characters/playable
'dardan':S(hc='hbrown',skin='skinb',top='navy',jacket='blackarm',pants='blackarm',boots='blackarm',pads='leather',padtrim='silver',beard='stubble',w='sword',hs='leather'),
'hasan':S(hair='spikes',hc='hblack',skin='skind',top='iron',pants='blackarm',broad=1,chain=1,beard='dense',w='axe',hs='leather'),
'tifa':S(hair='ponytail',hc='hdbrown',ribbon='bloodred',top='crimson',pants='hdbrown',fem=1,w='gauntlet',hs='leather'),
'claude':S(hair='medium',hc='hdbrown',top='navy',pants='blackarm',boots='blackarm',pads='navy',padtrim='silver',collar='silver',w='sword'),
'leona':S(hair='wavy',hc='hblond',skin='skinl',top='forest',under='cream',skirt=1,collar='cream',fem=1,w='staff'),
'lina':S(hair='long',hc='hbrown',top='white',jacket='crimson',pants='blackarm',fem=1,w='knife'),
'ivan':S(hair='parting',hc='hdbrown',top='white',jacket='leather',pants='olive',w='lance'),
'maksimo':S(hair='parting',hc='hbrown',top='hgray',jacket='hdbrown',pants='olive',beard='stubble',w='sword'),
'marven':S(hair='long',hc='hblack',top='leather',jacket='forest',pants='leather',beard='stubble',w='bow'),
'mikael':S(hair='forward',hc='hbrown',top='blackarm',pants='blackarm',boots='blackarm',cape='blackarm',beard='chin',w='knife'),
'elena':S(hair='braid',hc='hblond',skin='skinl',top='cream',under='lightblue',skirt=1,apron='white',fem=1,w='staff'),
'fabius':S(hc='horange',skin='skinl',top='navy',arm='navy',pads='silver',pants='blackarm',trim='silver',w='sword'),
'asta':S(hc='hblack',top='navy',arm='navy',pads='navy',padtrim='silver',pants='blackarm',beard='stubble',w='lance'),
'vector':S(hair='side',hc='hblack',top='blackarm',pants='hblack',beard='chin',w='knife'),
'kassandra':S(hair='braid',hc='hdbrown',skin='skinb',top='blackarm',jacket='leather',pads='leather',pants='blackarm',fem=1,w='greatsword'),
'rohan':S(hair='medium',hc='hblack',skin='skind',top='thatch',jacket='leather',pants='leather',w='blade'),
'shira':S(hair='bun',hc='hblack',skin='skinl',top='slate',robe=1,trim='hgray',fem=1,w='battle_staff'),
'rael':S(hair='curly',hc='hblack',skin='skind',top='leather',jacket='hblack',pants='hdbrown',w='sword'),
'matteo':S(hair='spikes',hc='hbrown',top='cream',jacket='hdbrown',pants='leather',broad=1,beard='full',w='lance'),
'luca':S(hair='forward',hc='hbrown',top='thatch',apron='hdbrown',pants='leather',beard='stubble',w='tome:fire'),
'jessy':S(hair='long',hc='hbrown',top='olive',pants='hdbrown',fem=1,crystal=1,w='tome:purple'),
'aldric':S(hc='hdbrown',top='navy',arm='blue',pads='silver',pants='navy',boots='blue',broad=1,beard='stubble',w='sword',shield='blue'),
'corvan':S(hair='medium',hc='hdbrown',top='hdbrown',jacket='hdbrown',pads='iron',pants='hdbrown',broad=1,beard='full',w='axe'),
'maike':S(hair='wavy',hc='hdbrown',top='blackarm',jacket='iron',cape='iron',pants='blackarm',fem=1,w='tome:umbra'),
'edric':S(hair='medium',hc='hbrown',top='navy',arm='navy',pads='silver',mount='griffon',mc='ochre',tack='navy',w='sword'),
'maluna':S(hair='long',hc='hdbrown',top='lightblue',arm='lightblue',pads='cream',mount='pegasus',mc='white',mane='hgray',tack='lightblue',fem=1,w='lance'),
'rijona':S(hair='curly',hc='hbrown',skin='skinl',top='blackarm',arm='iron',pads='bloodred',mount='wyvern',mc='slate',tack='bloodred',fem=1,w='axe'),
'aylin':S(hair='long',hc='hdbrown',top='crimson',arm='blackarm',pads='ochre',mount='horse',mc='hdbrown',mane='hblack',tack='crimson',fem=1,w='sword'),
}
ST_={ # story figures whose looks are documented
'riku':S(hc='hgray',top='navy',robe=1,trim='silver',w='sword'),'soran':S(hc='hdbrown',skin='skinl',top='blackarm',robe=1,trim='ochre'),
'bashkim':S(hair='parting',hc='hdbrown',skin='skinb',top='iron',arm='silver',pads='silver',pants='iron',boots='iron',w='sword'),
'rayloth':S(hair='spikes',hc='hgray',skin='skinb',top='leather',cape='blackarm',pants='leather',w='sword'),
'kallias':S(hc='hdbrown',skin='skinb',top='white',jacket='navy',pants='leather',beard=0),
'oswin':S(hair='medium',hc='hgray',head='hat',beard='long',top='thatch',jacket='leather',pants='leather'),
'laurent':S(hair='parting',hc='hgray',top='white',jacket='lightblue',pants='slate',cape='blue'),
'general_black':S(head='great_helm',arm='blackarm',top='blackarm',pads='blackarm',pants='blackarm',boots='blackarm',broad=1,cape='blackarm',w='greatsword'),
'silver_knight':S(head='great_helm',arm='silver',top='iron',pads='silver',pants='silver',boots='silver',cape='white',w='sword'),
'red_soldier':S(head='great_helm',arm='bloodred',top='blackarm',pads='bloodred',pants='bloodred',boots='bloodred',broad=1,trim='blackarm',w='lance',shield='bloodred'),
}
FAC={'blue':('blue','navy'),'red':('red','crimson'),'green':('green','forest')}
def generic(c1,c2): return {
'swordsman':S(top=c1,pads='leather',w='sword',hc='hdbrown'),'lancer':S(top=c1,arm='iron',head='helm',pants=c2,w='lance'),'axe_fighter':S(top=c1,skin='skinb',hc='hblack',broad=1,beard='full',pads='leather',w='axe',pants='leather'),
'archer':S(top=c1,cape=c2,hc='hbrown',w='bow',pants='leather'),'thief':S(top='blackarm',cape=c1,head='hood',w='knife'),'martial_artist':S(top=c1,skin='skinb',hair='spikes',hc='hblack',w='gauntlet',pants='cream'),
'mage':S(top=c1,robe=1,trim='ochre',cape=c2,hc='hgray',w='tome:fire'),'cleric':S(top='white',robe=1,trim=c1,hair='long',hc='hblond',fem=1,w='staff'),
'knight':S(head='great_helm',arm='iron',top=c1,pads=c1,pants='iron',boots='iron',broad=1,trim=c1,w='lance',shield=c1),'cavalier':S(head='helm',arm='iron',top=c1,pads=c1,mount='horse',mc='hbrown',mane='hblack',tack=c1,w='lance'),
'pegasus_rider':S(hair='braid',hc='hbrown',top=c1,arm=c1,pads='silver',mount='pegasus',mc='white',mane='hgray',tack=c1,fem=1,w='lance'),'griffon_rider':S(head='helm',arm='iron',top=c1,pads=c1,mount='griffon',mc='ochre',tack=c1,w='sword'),'wyvern_rider':S(head='helm',arm='iron',top=c1,pads=c1,mount='wyvern',mc='slate',tack=c1,w='axe')}
SP={'cultist':S(top='umbra',robe=1,cape='umbra',head='hood',trim='ash',w='tome:umbra'),'cult_warrior':S(top='umbra',arm='blackarm',cape='umbra',head='hood',pads='blackarm',w='sword'),
'pirate':S(head='shawl',trim='red',hc='hblack',skin='skinb',top='white',jacket='leather',pants='navy',beard='full',w='axe'),'pirate_captain':S(head='captains_hat',hair='long',hc='hblack',skin='skinb',top='white',jacket='crimson',pants='blackarm',beard='full',w='sword'),
'bandit':S(head='shawl',trim='leather',hc='hbrown',top='leather',pants='hdbrown',beard='stubble',broad=1,w='axe'),'mercenary_iron_claw':S(head='helm',arm='iron',top='hgray',pads='blackarm',pants='blackarm',w='greatsword'),
'soldier_adolla':S(head='helm',arm='silver',top='blue',pads='blue',pants='navy',w='lance',shield='blue'),'soldier_vaestrall':S(head='helm',arm='blackarm',top='black',pads='ochre',pants='blackarm',w='lance',shield='blackarm'),'guard_thysia':S(head='helm',arm='ochre',top='white',pads='ochre',cape='blue',pants='white',w='lance',shield='blue'),
'rebel':S(hc='hdbrown',skin='skinb',top='leather',jacket='olive',pants='hdbrown',cape='autumn',w='sword'),'citizen_man':S(hc='hbrown',top='thatch',pants='leather'),'citizen_woman':S(hair='braid',hc='hdbrown',top='terra',under='cream',skirt=1,fem=1),'merchant':S(head='hat',hc='hgray',top='green',jacket='leather',pants='leather',beard='full'),'monk':S(top='thatch',robe=1,hc='hdbrown'),
'beast':dict(S(),kind='beast'),'golem':dict(S(),kind='golem'),'light_guardian':dict(S(),kind='wraith')}
SETS=[('playable',P),('story',ST_)]+[(f'classes_{k}',generic(*v)) for k,v in FAC.items()]+[('enemies_npcs',SP)]
SHEETS={(g,n):sheet_for(s) for g,d in SETS for n,s in d.items()}
def overview(keys,path,row=0,col=0,cols=14,k=3,bg=(102,133,83),cell=48):
    n=len(keys); c=np.zeros(((n+cols-1)//cols*cell,cols*cell,4),np.uint8); c[...]=(*bg,255)
    for i,key in enumerate(keys):
        sh,z=SHEETS[key]; im=sh[row*z:row*z+z,col*z:col*z+z]; over(c,im,(i%cols)*cell+(cell-z)//2,(i//cols)*cell+(cell-z)-(6 if z==32 else 0))
    scale(c,k).save(path)
if __name__=='__main__':
    overview([('playable',n) for n in P],'/tmp/u1.png'); overview([(g,n) for g,d in SETS[1:3]+SETS[5:] for n in d],'/tmp/u2.png')
    c=[]
    for key in(('playable','edric'),('playable','rijona'),('playable','aylin'),('playable','maluna')):
        s,z=SHEETS[key]; b=np.zeros((192,192,4),np.uint8); b[...]=(102,133,83,255); over(b,s); c.append(b)
    scale(np.concatenate(c,1),2).save('/tmp/u3.png')
