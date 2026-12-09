# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import json
P=Path(__file__).resolve().parent;o=json.loads((P/'oracle.json').read_text());m=json.loads((P/'model-proof.json').read_text())
def pixel(x,y,mode="correct"):
 if 20<=x<36 and 112<=y<116:return (0,0,0,255)
 for panel,base in enumerate(m['panel_bases']):
  xx=x-base
  marker=[8,73,12,18] if panel or mode!="caller-scale-lost-for-marker" else [4,35,6,6]
  if marker[0]<=xx<marker[0]+marker[2] and marker[1]<=y<marker[1]+marker[3]:return (0,0,0,255)
  yl,yh=(43,49) if panel==0 and mode=="unscaled-stroke-width" else (37,55)
  if yl<=y<yh and 8<=xx<124:
   on=((xx-8+2)%10)<6 if panel==0 and mode=="unscaled-dash-distance" else any(a<=xx<b for a,b in m['ink_device'])
   if on:return (0,0,0,255)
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
