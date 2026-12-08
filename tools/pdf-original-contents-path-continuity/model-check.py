# SPDX-License-Identifier: MIT
# Independent bounded analytic geometry model; not a PDF renderer.
from pathlib import Path
import json,math
p=Path(__file__).resolve().parent;o=json.loads((p/'oracle.json').read_text())
labels=['split-path','unsplit-control','flat-control']
names=['lose-pending-path','horizontal-only','vertical-only','independently-capped-halves']
polygon=[(24,24),(96,24),(96,104),(80,104),(80,40),(24,40)]
def inside(x,y,r):return r[0]<x<r[0]+r[2] and r[1]<y<r[1]+r[3]
def full(x,y):return inside(x,y,[24,24,72,16]) or inside(x,y,[80,40,16,64])
def horizontal(x,y):return inside(x,y,[24,24,64,16])
def vertical(x,y):return inside(x,y,[80,32,16,72])
def paint(x,y,model='correct'):
 if inside(x,y,[376,128,4,4]):return 0
 for panel in range(3):
  xx=x-panel*128
  if panel>0 or model=='correct':
   if full(xx,y):return 0
  elif model=='horizontal-only':
   if horizontal(xx,y):return 0
  elif model=='vertical-only':
   if vertical(xx,y):return 0
  elif model=='independently-capped-halves':
   if horizontal(xx,y) or vertical(xx,y):return 0
 return 255
def distance(x,y,a,b):
 dx,dy=b[0]-a[0],b[1]-a[1];t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy)))
 return math.hypot(x-a[0]-t*dx,y-a[1]-t*dy)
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
     panel=labels.index(r['id'].split('/')[0])
     minimum=min(minimum,*(distance(x-panel*128,y,a,polygon[(i+1)%len(polygon)]) for i,a in enumerate(polygon)))
 assert visits==6336*scale*scale and wrong==0
 assert models=={n:v*scale*scale for n,v in zip(names,[720,400,336,16])}
 rows.append(dict(dpi=72*scale,visits=visits,oracle_model_mismatches=wrong,wrong_models=models))
assert minimum==2.25
print(json.dumps(dict(status='Analytic only; no PDF or product render',minimum_finite_outline_clearance_points=minimum,checks=rows),indent=2))
