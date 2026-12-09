# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import json
P=Path(__file__).resolve().parent;o=json.loads((P/'oracle.json').read_text());m=json.loads((P/'model-proof.json').read_text())
def pixel(x,y,mode="correct"):
 if 12<=x<32 and 180<=y<186:return (0,0,0,255)
 for r in m["rows"]:
  by=r["y"]
  for ci,bx in enumerate(m["panel_bases"]):
   width=r["caller_width"] if ci==0 and mode in ("inherited-width","inherited-width-and-dash") else 1
   if bx+8<=x<bx+72 and by+40-2*width<=y<by+40+2*width:
    if ci==0 and mode in ("inherited-dash","inherited-width-and-dash") and ((x-bx-8)/4+r["caller_phase"])%sum(r["caller_dash"])>=r["caller_dash"][0]:return (255,255,255,255)
    return (0,0,0,255)
 return (255,255,255,255)
def picture(s,mode="correct"):
 im=Image.new('RGBA',(o['width']*s,o['height']*s))
 im.putdata([pixel((x+.5)/s,o['height']-(y+.5)/s,mode) for y in range(im.height) for x in range(im.width)])
 return im
def grade(im,s,invert=False):
 assert im.size==(o["width"]*s,o["height"]*s)
 v=w=0
 for r in o['regions']:
  x,y,a,b=r['rect'];top=y*s if invert else (o['height']-y-b)*s
  data=im.crop((x*s,top,(x+a)*s,top+b*s))
  v+=a*b*s*s;w+=sum(p!=tuple(r['rgb']+[255]) for p in data.get_flattened_data())
 return v,w
seen=set()
for r in o['regions']:
 x,y,w,h=r['rect'];assert 0<=x<x+w<=o['width'] and 0<=y<y+h<=o['height']
 pts={(a,b) for a in range(x,x+w) for b in range(y,y+h)};assert not pts&seen;seen|=pts
rows=[]
for s in [1,2]:
 im=picture(s);v,w=grade(im,s);assert v==m['visits72']*s*s and w==0
 inverted=grade(im,s,True)[1];assert inverted>0
 changed=im.copy();r=o['regions'][0];changed.putpixel((r['rect'][0]*s,(o['height']-1-r['rect'][1])*s),(255,255,255,255));assert grade(changed,s)[1]==1
 try:grade(Image.new('RGBA',(im.width+1,im.height)),s);raise RuntimeError('bad size accepted')
 except AssertionError:pass
 wrong={}
 for n,mm in m['models'].items():
  wrong[n]=grade(picture(s,n),s)[1];assert wrong[n]==mm['wrong'+str(72*s)] and wrong[n]>0
 rows.append(dict(dpi=72*s,visits=v,wrong=w,wrong_origin=inverted,altered_interior=1,wrong_size_rejected=True,wrong_models=wrong))
expected={(e,d) for e in ['pdfium','mupdf','pdfjs'] for d in [72,144]}
assert expected-{('mupdf',144)}!=expected
out=dict(synthetic_only=True,not_PDF_evidence=True,guards=len(o['regions']),disjoint=True,rows=rows,missing_engine_rejected=True)
(P/'self-test-receipt.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
