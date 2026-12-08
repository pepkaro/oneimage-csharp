# SPDX-License-Identifier: MIT
# Independent analytic geometry only; no PDF rendering.
from pathlib import Path
import json,math
o=json.loads((Path(__file__).resolve().parent/'oracle.json').read_text())
def distance(x,y,a,b):
 ux,uy=b[0]-a[0],b[1]-a[1]
 t=max(0,min(1,((x-a[0])*ux+(y-a[1])*uy)/(ux*ux+uy*uy)))
 return math.hypot(x-a[0]-t*ux,y-a[1]-t*uy)
minimum=math.inf;rows=[]
for scale in (1,2):
 checked=wrong=negative=0
 for r in o['regions']:
  left,bottom,width,height=r['rect'];panel=left//144
  v=[(16,32),(80,32),(112,64),(48,64)] if panel<2 else [(32,32),(96,32),(96,64),(32,64)]
  for yy in range(bottom*scale,(bottom+height)*scale):
   for xx in range(left*scale,(left+width)*scale):
    x,y=(xx+.5)/scale-panel*144,(yy+.5)/scale
    inside=(32<=y<=64 and y-16<=x<=y+48) if panel<2 else (32<=y<=64 and 32<=x<=96)
    checked+=1;wrong+=([0 if inside else 255]*3!=r['rgb'])
    if panel==0:negative+=([0 if (32<=y<=64 and 32<=x<=96) else 255]*3!=r['rgb'])
    minimum=min(minimum,*(distance(x,y,a,v[(i+1)%4]) for i,a in enumerate(v)))
 assert checked==5760*scale*scale and wrong==0 and negative==32*scale*scale
 rows.append(dict(dpi=72*scale,checked=checked,wrong=wrong,negative=negative))
assert minimum==2.25
print(json.dumps(dict(status='Analytic only; no rendering',minimum_distance_points=minimum,checks=rows),indent=2))
