"""Checks the body axis: centre of head, torso and feet per figure, without weapon, cape and shield"""
import units as U, numpy as np
def centers(s):
    s=dict(s,w=None,cape=None,shield=None,ribbon=s['ribbon']); a=U.outline(U.person2(s,'q','i',0),U.OUT); o=[]
    for y0,y1 in((6,13),(15,21),(26,30)):
        xs=[(np.where(a[y,:,3]>200)[0]) for y in range(y0,y1)]; xs=[(x[0]+x[-1])/2 for x in xs if len(x)]; o.append(np.mean(xs))
    return o
if __name__=='__main__':
    for ax,hx,rb in((None,1,(.5,-.6)),(None,0,(0,0)),(None,0,(0,.5)),(None,0,(0,1.0)),(None,-1,(-.5,0))):
        U.HEADX=hx; U.AX.update(torso=rb[0],leg=rb[1]); M=np.array([centers(U.P[n]) for n in('dardan','fabius','ivan','maksimo','luca','claude')]); print('Head',hx,'Torso/Leg',rb,'-> centre of head/torso/feet',M.mean(0).round(2))
