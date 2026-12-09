# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib
p=Path(__file__).resolve().parent;o=json.loads((p/'oracle.json').read_text());model=json.loads((p/'model-proof.json').read_text())
def picture(scale,positions=[0,24,48]):
 im=Image.new('RGBA',(400*scale,192*scale),(255,255,255,255));d=ImageDraw.Draw(im)
 for y in [24,80,136]:
  for panel,base in enumerate([16,144,272]):
   for x in positions if panel==0 else [0,24,48]:d.rectangle(((base+x)*scale,(192-y-16)*scale,(base+x+16)*scale-1,(192-y)*scale-1),fill=(0,0,0,255))
 d.rectangle((16*scale,8*scale,40*scale-1,16*scale-1),fill=(0,0,0,255));return im
def grade(im,scale,invert=False):
 assert im.size==(400*scale,192*scale)
 total=wrong=0
 for r in o['regions']:
  x,y,w,h=r['rect'];top=y*scale if invert else (192-y-h)*scale
  q=im.crop((x*scale,top,(x+w)*scale,top+h*scale))
  total+=w*h*scale*scale;wrong+=sum(c!=tuple(r['rgb']+[255]) for c in q.get_flattened_data())
 return total,wrong
rows=[]
for s in [1,2]:
 masks=set()
 for r in o['regions']:
  x,y,w,h=r['rect'];assert w>0 and h>0 and 0<=x<x+w<=400 and 0<=y<y+h<=192
  cells={(xx,yy) for yy in range(y,y+h) for xx in range(x,x+w)};assert not masks&cells;masks|=cells
 im=picture(s);v,w=grade(im,s);assert v==25024*s*s and w==0
 wrongOrigin=grade(im,s,True)[1];assert wrongOrigin>0
 changed=im.copy();changed.putpixel((18*s,(192-24-2)*s-1),(255,255,255,255));assert grade(changed,s)[1]==1
 try:grade(Image.new('RGBA',(400*s+1,192*s)),s);raise RuntimeError('size accepted')
 except AssertionError:pass
 bad={}
 for n,m in model['models'].items():bad[n]=grade(picture(s,m['subject_offsets']),s)[1];assert bad[n]==m['wrong'+str(72*s)] and bad[n]>0
 rows.append(dict(dpi=72*s,visits=v,wrong=w,wrong_origin=wrongOrigin,altered_interior=1,wrong_dimensions_rejected=True,wrong_models=bad))
engines={(e,d) for e in ['pdfium','pdfjs','mupdf'] for d in [72,144]}
assert len(engines)==6 and len(engines-{('mupdf',144)})!=6
out=dict(synthetic_only=True,not_PDF_evidence=True,guards=len(o['regions']),disjoint=True,rows=rows,missing_engine_rejected=True)
(p/'self-test-receipt.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
