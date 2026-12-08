# SPDX-License-Identifier: MIT
# Analytic discrimination only; not a PDF renderer.
from pathlib import Path
import json,math
o=json.loads((Path(__file__).resolve().parent/'oracle.json').read_text())
labels=['explicit-zero','omission-control','direct-miter-control','flat-miter-control','flat-bevel-control']
kinds=['miter','bevel','miter','miter','bevel']
miter=[(24,12),(108,12),(108,96),(68,96),(68,52),(24,52)]
bevel=[(24,12),(88,12),(108,32),(108,96),(68,96),(68,52),(24,52)]
def inside(x,y,kind):
 body=(24<x<108 and 12<y<52) or (68<x<108 and 52<=y<96)
 return body and (kind=='miter' or not(x>88 and y<32 and x-y>76))
def distance(x,y,a,b):
 ux,uy=b[0]-a[0],b[1]-a[1];t=max(0,min(1,((x-a[0])*ux+(y-a[1])*uy)/(ux*ux+uy*uy)))
 return math.hypot(x-a[0]-t*ux,y-a[1]-t*uy)
minimum=math.inf;rows=[]
for scale in [1,2]:
 visits=wrong=zero_ignored=omission_defaulted=0
 for r in o['regions']:
  panel=labels.index(r['id'].split('/')[0]);v=miter if kinds[panel]=='miter' else bevel
  left,bottom,width,height=r['rect']
  for yy in range(bottom*scale,(bottom+height)*scale):
   for xx in range(left*scale,(left+width)*scale):
    x,y=(xx+.5)/scale-panel*128,(yy+.5)/scale
    value=0 if inside(x,y,kinds[panel]) else 255
    visits+=1;wrong+=([value]*3!=r['rgb'])
    minimum=min(minimum,*(distance(x,y,a,v[(i+1)%len(v)]) for i,a in enumerate(v)))
    if panel==0:zero_ignored+=([0 if inside(x,y,'bevel') else 255]*3!=r['rgb'])
    if panel==1:omission_defaulted+=([0 if inside(x,y,'miter') else 255]*3!=r['rgb'])
 assert visits==10400*scale*scale and wrong==0
 assert zero_ignored==omission_defaulted==16*scale*scale
 rows.append(dict(dpi=72*scale,visits=visits,oracle_model_mismatches=wrong,explicit_zero_ignored_mismatches=zero_ignored,omission_defaulted_mismatches=omission_defaulted))
assert 3.18<minimum<3.19
print(json.dumps(dict(status='Analytic only; no PDF or product rendering',minimum_distance_points=minimum,checks=rows),indent=2))
