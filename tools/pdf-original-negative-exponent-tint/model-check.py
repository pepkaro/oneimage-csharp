# SPDX-License-Identifier: MIT
# Independent bounded analytic pixel model; not a renderer.
from pathlib import Path
import json,math
P=Path(__file__).resolve().parent
o=json.loads((P/'oracle.json').read_text())
ys=[24,68,112];values=[255,255,0];tints=[0.25,0.5,1]
labels=['negative-exponent','constant-tint-control','flat-control']
names=['positive-N1','zero-exponent','return-C0','omitted-paint','always-white','tint-direct']
def inside(x,y,r):return r[0]<x<r[0]+r[2] and r[1]<y<r[1]+r[3]
def paint(x,y,model='correct'):
 v=255
 for p in range(3):
  for r in range(3):
   if inside(x,y,[p*120+24,ys[r],72,28]):
    v=values[r]
    if p==0:
     if model in ['positive-N1','zero-exponent','return-C0']:v=0
     elif model=='omitted-paint':v=255-values[r]
     elif model=='always-white':v=255
     elif model=='tint-direct':v=math.floor(tints[r]*255+0.5)
 if inside(x,y,[352,156,4,4]):v=0
 return v
rows=[];minimum=math.inf
for scale in [1,2]:
 visits=wrong=0;models={n:0 for n in names}
 for r in o['regions']:
  left,bottom,width,height=r['rect']
  for yy in range(bottom*scale,(bottom+height)*scale):
   for xx in range(left*scale,(left+width)*scale):
    x,y=(xx+.5)/scale,(yy+.5)/scale
    visits+=1;wrong+=([paint(x,y)]*3!=r['rgb'])
    for n in names:models[n]+=([paint(x,y,n)]*3!=r['rgb'])
    if not r['id'].startswith('page/'):
     label,t,_=r['id'].split('/');panel=labels.index(label);row=int(t[5:])
     rr=[panel*120+24,ys[row],72,28]
     if inside(x,y,rr):d=min(x-rr[0],rr[0]+rr[2]-x,y-rr[1],rr[1]+rr[3]-y)
     else:d=math.hypot(max(rr[0]-x,0,x-rr[0]-rr[2]),max(rr[1]-y,0,y-rr[1]-rr[3]))
     minimum=min(minimum,d)
 assert visits==13520*scale*scale and wrong==0 and all(v>0 for v in models.values())
 rows.append(dict(dpi=72*scale,visits=visits,oracle_model_mismatches=wrong,wrong_models=models))
assert minimum==4.25
assert [min(1,max(0,-1+1/x)) for x in tints]==[1,1,0]
print(json.dumps(dict(status='Analytic only; no PDF/product rendering',minimum_patch_outline_clearance_points=minimum,checks=rows),indent=2))
