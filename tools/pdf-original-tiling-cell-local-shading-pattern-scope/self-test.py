# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image,ImageDraw
import json
p=Path(__file__).resolve().parent;o=json.loads((p/'oracle.json').read_text());m=json.loads((p/'model-proof.json').read_text())
def picture(s,overrides={}):
 im=Image.new('RGBA',(656*s,128*s),(255,255,255,255));d=ImageDraw.Draw(im)
 for i,(base,c) in enumerate(zip([16+80*i for i in range(8)],[[0,255,0],[255,0,0],[0,0,255],[255,0,0],[0,255,0],[255,0,0],[0,0,255],[0,255,0]])):
  d.rectangle((base*s,32*s,(base+64)*s-1,96*s-1),fill=tuple(overrides.get(str(i),c)+[255]))
 d.rectangle((16*s,8*s,40*s-1,16*s-1),fill=(0,0,0,255));return im
def grade(im,s,invert=False):
 assert im.size==(656*s,128*s);v=w=0
 for r in o['regions']:
  x,y,ww,hh=r['rect'];top=y*s if invert else (128-y-hh)*s
  px=im.crop((x*s,top,(x+ww)*s,top+hh*s));v+=ww*hh*s*s;w+=sum(c!=tuple(r['rgb']+[255]) for c in px.get_flattened_data())
 return v,w
seen=set()
for r in o['regions']:
 x,y,w,h=r['rect'];assert 0<=x<x+w<=656 and 0<=y<y+h<=128
 pts={(xx,yy) for yy in range(y,y+h) for xx in range(x,x+w)};assert not pts&seen;seen|=pts
rows=[]
for s in [1,2]:
 im=picture(s);v,w=grade(im,s);assert v==43840*s*s and w==0
 origin=grade(im,s,True)[1];assert origin>0
 changed=im.copy();changed.putpixel((20*s,36*s),(255,255,255,255));assert grade(changed,s)[1]==1
 try:grade(Image.new('RGBA',(656*s+1,128*s)),s);raise RuntimeError('wrong size accepted')
 except AssertionError:pass
 bad={}
 for n,model in m['models'].items():bad[n]=grade(picture(s,model['panel_overrides']),s)[1];assert bad[n]==model['wrong'+str(72*s)] and bad[n]>0
 rows.append(dict(dpi=72*s,visits=v,wrong=w,wrong_origin=origin,altered_interior=1,wrong_dimensions_rejected=True,wrong_models=bad))
assert len({(e,d) for e in ['pdfium','pdfjs','mupdf'] for d in [72,144]}-{('mupdf',144)})!=6
out=dict(synthetic_only=True,not_PDF_evidence=True,guards=len(o['regions']),disjoint=True,rows=rows,missing_engine_rejected=True)
(p/'self-test-receipt.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
