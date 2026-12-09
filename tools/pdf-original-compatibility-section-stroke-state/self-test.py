# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import json
P=Path(__file__).resolve().parent;o=json.loads((P/'oracle.json').read_text());m=json.loads((P/'capture-models.json').read_text())
def pixel(x,y,mode="correct"):
 if 16<=x<40 and 144<=y<152:return (0,0,0,255)
 for panel,base in enumerate([16,152,288]):
  xx=x-base
  if not 0<=xx<96:continue
  for cy in [56,104]:
   if panel==0 and cy==104 and mode=='ignore-entire-compatibility-section':continue
   half=2 if panel==0 and cy==56 and mode!='correct' else 6
   if cy-half<=y<cy+half:return (0,0,0,255)
 return (255,255,255,255)
def picture(s,mode='correct'):
 im=Image.new('RGBA',(416*s,160*s));im.putdata([pixel((x+.5)/s,160-(y+.5)/s,mode) for y in range(im.height) for x in range(im.width)]);return im
def grade(im,s,invert=False):
 assert im.size==(416*s,160*s)
 visits=wrong=0
 for r in o['regions']:
  x,y,w,h=r['rect'];top=y*s if invert else (160-y-h)*s
  px=im.crop((x*s,top,(x+w)*s,top+h*s));visits+=w*h*s*s;wrong+=sum(v!=tuple(r['rgb']+[255]) for v in px.get_flattened_data())
 return visits,wrong
seen=set()
for r in o['regions']:
 x,y,w,h=r['rect'];assert 0<=x<x+w<=416 and 0<=y<y+h<=160
 a={(xx,yy) for xx in range(x,x+w) for yy in range(y,y+h)};assert not a&seen;seen|=a
rows=[]
for s in [1,2]:
 im=picture(s);v,w=grade(im,s);assert w==0 and v==12432*s*s
 bad={}
 for n,c in m['models'].items():bad[n]=grade(picture(s,n),s)[1];assert bad[n]==c['wrong'+str(72*s)] and bad[n]>0
 wrong_origin=grade(im,s,True)[1];assert wrong_origin>0
 changed=im.copy();r=o['regions'][0];changed.putpixel((r['rect'][0]*s,(160-1-r['rect'][1])*s),(255,255,255,255));assert grade(changed,s)[1]==1
 try:grade(Image.new('RGBA',(im.width+1,im.height)),s);raise RuntimeError('bad size accepted')
 except AssertionError:pass
 rows.append(dict(dpi=72*s,visits=v,wrong=0,wrong_origin=wrong_origin,altered_interior_rejected=True,wrong_size_rejected=True,wrong_models=bad))
required={(e,d) for e in ['pdfium','mupdf','pdfjs'] for d in [72,144]}
def complete(rows):return len(rows)==6 and set(rows)==required
assert complete(list(required)) and not complete(list(required-{('mupdf',144)}))
out=dict(synthetic_only=True,not_PDF_evidence=True,guards=44,disjoint=True,rows=rows,missing_engine_rejected=True)
(P/'self-test-receipt.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
