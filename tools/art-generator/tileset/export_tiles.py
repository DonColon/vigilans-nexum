"""Writes the atlas and the maps to src/assets, the Tiled files to tiled/ and a preview to output/.
Maps that exist already are kept, since they may have been edited by hand; they only get the field "lighting" when they
have none. --overwrite-maps generates them anew.
Run: python tools/art-generator/tileset/export_tiles.py [--overwrite-maps]  (needs numpy and Pillow, see README.md)."""
import json,os,shutil,sys
OVERWRITE='--overwrite-maps' in sys.argv[1:]
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
from demos import *
from chapters import CHAPTERS
from xml.sax.saxutils import quoteattr as Q
ASSETS=os.path.join(HERE,'..','..','..','src','assets'); TILED=os.path.join(HERE,'tiled')
PREVIEW=os.path.join(HERE,'output'); shutil.rmtree(PREVIEW,ignore_errors=True)
for d in(f'{ASSETS}/tilesets',f'{ASSETS}/data/maps',f'{ASSETS}/data/tilesets',f'{TILED}/maps',PREVIEW): os.makedirs(d,exist_ok=True)
def save(a,p): Image.fromarray(a).save(p)
def write(p,s):
    with open(p,'w',encoding='utf-8',newline='\n') as f: f.write(s)
kept=[]
def write_map(p,s):
    if os.path.exists(p) and not OVERWRITE: kept.append(os.path.basename(p))
    else: write(p,s)
def add_lighting(p,light):
    """Adds the field at the end of a map that has none, the rest of the file stays as it is"""
    with open(p,encoding='utf-8',newline='') as f: s=f.read()
    if light is None or 'lighting' in json.loads(s): return
    end=s.rstrip(); body=end[:-1].rstrip(); gap=end[len(body):-1]
    write(p,body+(','+gap+'\t' if gap else ', ')+'"lighting": '+json.dumps(light)+end[len(body):]+s[len(end):])
save(ATLAS,f'{ASSETS}/tilesets/vigilans-24.png')
# names -> index
names={r['name']:dict(index=idx(r['name']),width=POS[r['name']][2],height=POS[r['name']][3],terrain=r['terrain'],group=r['group']) for r in REG if '~' not in r['name']}
write(f'{TILED}/vigilans-24.index.json',json.dumps(names,ensure_ascii=False,indent=1))
# animations: one list of frames per tile, grouped by pace; a lone fire starts at a frame of its own in the game
SCATTER=('blaze','campfire','torch')
def pace(r): return 260 if any(w in r['group'] for w in('water','sea','wharf','canal')) else 160
# TSX
used={}
for r in REG:
    for j in range(POS[r['name']][3]):
        for i in range(POS[r['name']][2]): used[idx(r['name'],i,j)]=r
COL=['#7fa653','#b39570','#c09d6d','#4b7d8e','#888b8c','#8d3236','#354d80','#47306e','#587d4b','#dfcb9b']
x=['<?xml version="1.0" encoding="UTF-8"?>',f'<tileset version="1.10" tiledversion="1.10.2" name="vigilans-24" tilewidth="{T}" tileheight="{T}" tilecount="{COLS*ROWS}" columns="{COLS}">',f' <image source="../../../../src/assets/tilesets/vigilans-24.png" width="{COLS*T}" height="{ROWS*T}"/>']
for k in sorted(used):
    r=used[k]; b=[]
    if '~' not in r['name']:
        pr=[f'<property name="name" value={Q(r["name"])}/>']
        if k in TERR: pr.append(f'<property name="terrain" value="{TERR[k]}"/>')
        b.append('<properties>'+''.join(pr)+'</properties>')
        if k in ANI: b.append('<animation>'+''.join(f'<frame tileid="{v}" duration="{pace(r)}"/>' for v in ANI[k])+'</animation>')
        x.append(f' <tile id="{k}">'+''.join(b)+'</tile>')
moving={}
for k in sorted(ANI):
    r=used[k]; moving.setdefault((pace(r),r['name'] in SCATTER),[]).append([int(v) for v in ANI[k]])
write(f'{ASSETS}/data/tilesets/vigilans-24.animations.json','{\n\t"format": "vigilans-tile-animations",\n\t"version": 1,\n\t"groups": [\n'+',\n'.join(f'\t\t{{ "duration": {d}, "scatter": {json.dumps(s)}, "tiles": {json.dumps(t)} }}' for (d,s),t in sorted(moving.items()))+'\n\t]\n}\n')
x.append(' <wangsets>')
for n,(name,mm) in enumerate(AUTO.items()):
    x.append(f'  <wangset name={Q(name)} type="mixed" tile="{idx(mm[255])}"><wangcolor name={Q(name)} color="{COL[n%len(COL)]}" tile="{idx(mm[255])}" probability="1"/>')
    for m,tn in mm.items(): x.append(f'   <wangtile tileid="{idx(tn)}" wangid="'+','.join('1' if m>>b&1 else '0' for b in range(8))+'"/>')
    x.append('  </wangset>')
x+=[' </wangsets>','</tileset>']; write(f'{TILED}/vigilans-24.tsx','\n'.join(x))
stats=[]; ims=[]
for fn in ALL+CHAPTERS:
    m=fn(); fg=1; o=['<?xml version="1.0" encoding="UTF-8"?>',f'<map version="1.10" tiledversion="1.10.2" orientation="orthogonal" renderorder="right-down" width="{m.w}" height="{m.h}" tilewidth="{T}" tileheight="{T}" infinite="0" nextlayerid="{len(LAY)+1}" nextobjectid="1">',' <tileset firstgid="1" source="../vigilans-24.tsx"/>']
    ls=[l for l in LAY if any(i>=0 for i in m.L[l])]
    for q,l in enumerate(ls): o.append(f' <layer id="{q+1}" name="{l}" width="{m.w}" height="{m.h}"><data encoding="csv">\n'+',\n'.join(','.join(str(i+1) for i in m.L[l][r*m.w:(r+1)*m.w]) for r in range(m.h))+'\n</data></layer>')
    o.append('</map>'); mid=m.name.replace('_','-'); write_map(f'{TILED}/maps/{mid}.tmx','\n'.join(o))
    fr={i for l in ls for i in m.L[l] if i in TERR}
    write_map(f'{ASSETS}/data/maps/{mid}.tilemap.json',json.dumps(dict(format='vigilans-tilemap',version=1,**({'wiki':m.wiki} if m.wiki else {}),columns=m.w,rows=m.h,tileWidth=T,tileHeight=T,tileset='vigilans-24',background='#241b28',layers=[dict(name=l,tiles=m.L[l]) for l in ls],tileTerrain={str(i):TERR[i] for i in sorted(fr)},defaultTerrain='wall',**({'lighting':m.lighting()} if m.lighting() else {})))); add_lighting(f'{ASSETS}/data/maps/{mid}.tilemap.json',m.lighting())
    im=m.lit(0); scale(im,2).convert('RGB').save(f'{PREVIEW}/{mid}.png'); ims.append((m,im)); stats.append(m.name)
# overview
def grid(sel,path,cw=720,ch=480,cols=2):
    W=Image.new('RGB',(cols*cw+(cols+1)*12,((len(sel)+cols-1)//cols)*(ch+12)+12),(28,24,36))
    for i,(m,im) in enumerate(sel):
        p=Image.fromarray(im).convert('RGB'); p=p.crop((max(0,(p.width-cw)//2),max(0,(p.height-ch)//2),max(0,(p.width-cw)//2)+min(cw,p.width),max(0,(p.height-ch)//2)+min(ch,p.height))); W.paste(p,(12+(i%cols)*(cw+12)+(cw-p.width)//2,12+(i//cols)*(ch+12)+(ch-p.height)//2))
    W.save(path)
grid(ims,f'{PREVIEW}/all-maps.png',cols=3)
b=np.zeros_like(ATLAS); b[...]=(58,52,68,255); over(b,ATLAS); scale(b,1).save(f'{PREVIEW}/atlas.png')
def gif(fn,name):
    m=fn(); fr=[scale(m.lit(f),2).convert('RGB').quantize(255,dither=0) for f in range(4)]; fr[0].save(f'{PREVIEW}/{name}.gif',save_all=True,append_images=fr[1:],duration=220,loop=0)
gif(velinor,'animated-velinor'); gif(kala,'animated-kala')
write(f'{PREVIEW}/asset-manifest-entry.json',json.dumps([{'id':'vigilans-24','type':'image','subtype':'spritesheet','url':'/tilesets/vigilans-24.png','layout':{'type':'grid','tileWidth':T,'tileHeight':T,'columns':COLS,'rows':ROWS}}],indent=2))
print(len([r for r in REG if '~' not in r['name']]),'tiles and objects,',len(AUTO),'autotiles,',len(ims),'maps')
if kept: print('kept',len(kept),'existing map files, --overwrite-maps generates them anew')
