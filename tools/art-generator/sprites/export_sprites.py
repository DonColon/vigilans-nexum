"""Writes the finished sprites and the modular layers to src/assets/sprites and an overview to output/.
Run: python tools/art-generator/sprites/export_sprites.py  (needs numpy and Pillow, see README.md)."""
import json,os,shutil
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
from units import *
from units import SHEETS
import modular
ASSETS=os.path.join(HERE,'..','..','..','src','assets','sprites')
PREVIEW=os.path.join(HERE,'output'); shutil.rmtree(PREVIEW,ignore_errors=True); os.makedirs(PREVIEW)
def save(a,p): Image.fromarray(a).save(p)
def sprite_id(g,n): return f'{g}/{n}'.replace('_','-')
listed=[]
for (g,n),(sh,z) in SHEETS.items():
    i=sprite_id(g,n); os.makedirs(os.path.dirname(f'{ASSETS}/{i}'),exist_ok=True); save(sh,f'{ASSETS}/{i}.png'); listed.append(dict(id=i,frame=z))
with open(f'{ASSETS}/sprites.json','w',encoding='utf-8',newline='\n') as f:
    json.dump(dict(rows=['idle_diagonal','walk_down','walk_diagonal_left','walk_up'],frames=4,right='mirror walk_diagonal_left',footY={'32':29,'48':44},sprites=listed),f,ensure_ascii=False,indent=1)
def ov(path,k=3):
    rows=[]; cols=14; cell=48; keys=list(SHEETS); n=len(keys); c=np.zeros(((n+cols-1)//cols*cell,cols*cell,4),np.uint8); c[...]=(*R['grass'][3],255)
    for i,key in enumerate(keys): sh,z=SHEETS[key]; over(c,sh[0:z,0:z],(i%cols)*cell+(cell-z)//2,(i//cols)*cell+(cell-z)-(6 if z==32 else 0))
    scale(c,k).save(path)
ov(f'{PREVIEW}/all-sprites.png')
mk=[k for k in SHEETS if SHEETS[k][1]==48 and k[1] not in('beast','golem')]; fr=[]
for f in range(4):
    c=np.zeros((4*52,len(mk)*50,4),np.uint8); c[...]=(*R['grass'][3],255)
    for i,k in enumerate(mk):
        for r_ in range(4): over(c,SHEETS[k][0][r_*48:r_*48+48,f*48:f*48+48],i*50+1,r_*52+2)
    fr.append(c)
fr=[scale(c,2).convert('RGB').quantize(255,dither=0) for c in fr]; fr[0].save(f'{PREVIEW}/animated-mounts.gif',save_all=True,append_images=fr[1:],duration=190,loop=0)
J=modular.export(f'{ASSETS}/modular',modular.Build())
print(len(SHEETS),'sprites,',len(J['bodies']),'bodies,',len(J['heads']),'heads,',len(J['weapons']),'weapons,',len(J['mounts']),'mounts')
