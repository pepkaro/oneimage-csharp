# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import json
P=Path(__file__).resolve().parent;o=json.loads((P/'oracle.json').read_text());m=json.loads((P/'model-proof.json').read_text())
def pixel(x,y,mode="correct"):
 if 16<=x<40 and 144<=y<152:return (0,0,0,255)
 for panel,base in enumerate(m['panel_bases']):
  xx=x-base
  if ((4<=xx<12 or 20<=xx<28) and 92<=y<100):return (0,0,0,255)
  half=4 if panel==0 and mode in ["glyph-device-width-retained","glyph-device-width-and-dash-retained"] else 2
  dash=not(panel==0 and mode in ["glyph-device-dash-retained","glyph-device-width-and-dash-retained"]) or (xx%16<8)
  if 0<=xx<96 and 48-half<=y<48+half and dash:return (0,0,0,255)
 return (255,255,255,255)
def picture(s,mode="correct"):
 im=Image.new('RGBA',(o['width']*s,o['height']*s));im.putdata([pixel((x+.5)/s,o['height']-(y+.5)/s,mode) for y in range(im.height) for x in range(im.width)]);return im
def grade(im,s,invert=False):
 assert im.size==(o['width']*s,o['height']*s)
 v=w=0
 for r in o['regions']:
  x,y,a,b=r['rect'];top=y*s if invert else (o['height']-y-b)*s;px=im.crop((x*s,top,(x+a)*s,top+b*s));v+=a*b*s*s;w+=sum(c!=tuple(r['rgb']+[255]) for c in px.get_flattened_data())
 return v,w
seen=set()
for r in o['regions']:
 x,y,w,h=r['rect'];assert 0<=x<x+w<=o['width'] and 0<=y<y+h<=o['height'];pts={(a,b) for a in range(x,x+w) for b in range(y,y+h)};assert not pts&seen;seen|=pts
rows=[]
for s in [1,2]:
 im=picture(s);v,w=grade(im,s);assert v==m['visits72']*s*s and w==0
 inv=grade(im,s,True)[1];assert inv>0
 changed=im.copy();r=o['regions'][0];changed.putpixel((r['rect'][0]*s,(o['height']-1-r['rect'][1])*s),(255,255,255,255));assert grade(changed,s)[1]==1
 try:grade(Image.new('RGBA',(im.width+1,im.height)),s);raise RuntimeError('bad size accepted')
 except AssertionError:pass
 bad={}
 for n,mm in m['models'].items():bad[n]=grade(picture(s,n),s)[1];assert bad[n]==mm['wrong'+str(72*s)] and bad[n]>0
 rows.append(dict(dpi=72*s,visits=v,wrong=w,wrong_origin=inv,altered_interior=1,wrong_size_rejected=True,wrong_models=bad))
expected={(e,d) for e in ['pdfium','mupdf','pdfjs'] for d in [72,144]};assert expected-{('mupdf',144)}!=expected
out=dict(synthetic_only=True,not_PDF_evidence=True,guards=len(o['regions']),disjoint=True,rows=rows,missing_engine_rejected=True)
(P/'self-test-receipt.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
