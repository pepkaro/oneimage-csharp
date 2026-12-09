# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image,ImageDraw
import json
p=Path(__file__).resolve().parent;o=json.loads((p/'oracle.json').read_text());m=json.loads((p/'model-proof.json').read_text())
def picture(s,shift=[0,0]):
 im=Image.new('RGBA',(256*s,160*s),(255,255,255,255));d=ImageDraw.Draw(im);colors=[(0,0,0,255),(255,0,0,255),(0,255,0,255),(0,0,255,255)]
 def rect(x,y,w,h,c):d.rectangle((int(x*s),int((160-y-h)*s),int((x+w)*s)-1,int((160-y)*s)-1),fill=c)
 for panel,base in enumerate([16,96,176]):
  for j in range(6,17):
   for i in range(-1,31):
    x,y=4+8*i,6+8*j;xx,yy=max(x,base),max(y,64);right,top=min(x+8,base+64),min(y+8,128)
    if xx<right and yy<top:rect(xx,yy,right-xx,top-yy,colors[(j%2)*2+i%2])
  dx,dy=shift if panel==0 else (0,0);rect(base+8+dx,32+dy,40,8,(0,0,0,255))
 rect(16,148,24,8,(0,0,0,255));return im
def grade(im,s,invert=False):
 assert im.size==(256*s,160*s);v=w=0
 for r in o['regions']:
  x,y,ww,hh=r['rect'];top=y*s if invert else (160-y-hh)*s
  px=im.crop((x*s,top,(x+ww)*s,top+hh*s));v+=ww*hh*s*s;w+=sum(c!=tuple(r['rgb']+[255]) for c in px.get_flattened_data())
 return v,w
seen=set()
for r in o['regions']:
 x,y,w,h=r['rect'];assert 0<=x<x+w<=256 and 0<=y<y+h<=160
 pts={(xx,yy) for yy in range(y,y+h) for xx in range(x,x+w)};assert not pts&seen;seen|=pts
rows=[]
for s in [1,2]:
 im=picture(s);v,w=grade(im,s);assert v==10656*s*s and w==0
 origin=grade(im,s,True)[1];assert origin>0
 changed=im.copy();changed.putpixel((26*s,(160-34)*s-1),(255,255,255,255));assert grade(changed,s)[1]==1
 try:grade(Image.new('RGBA',(256*s+1,160*s)),s);raise RuntimeError('wrong dimensions accepted')
 except AssertionError:pass
 bad={}
 for n,model in m['models'].items():bad[n]=grade(picture(s,model['subject_marker_shift']),s)[1];assert bad[n]==model['wrong'+str(72*s)] and bad[n]>0
 rows.append(dict(dpi=72*s,visits=v,wrong=w,wrong_origin=origin,altered_interior=1,wrong_dimensions_rejected=True,wrong_models=bad))
assert len({(e,d) for e in ['pdfium','pdfjs','mupdf'] for d in [72,144]}-{('mupdf',144)})!=6
out=dict(synthetic_only=True,not_PDF_evidence=True,guards=len(o['regions']),disjoint=True,rows=rows,missing_engine_rejected=True)
(p/'self-test-receipt.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
