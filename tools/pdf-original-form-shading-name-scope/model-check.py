# SPDX-License-Identifier: MIT
# Analytic oracle discrimination only; does not render a PDF.
from pathlib import Path
import json,math
o=json.loads((Path(__file__).resolve().parent/'oracle.json').read_text())
boxes={'A':[8,8,40,56],'B':[56,8,88,56],'P':[8,24,88,40]};order=['A','B','A','P']
models={'page-dictionary-everywhere':['P','P','P','P'],'first-name-binding-everywhere':['A','A','A','A'],'reuse-B-on-third-A':['A','B','B','P'],'last-form-binding-leaks-page':['A','B','A','A']}
def inside(x,y,b):return b[0]<x<b[2] and b[1]<y<b[3]
def distance(x,y,a,b):
 ux,uy=b[0]-a[0],b[1]-a[1];t=max(0,min(1,((x-a[0])*ux+(y-a[1])*uy)/(ux*ux+uy*uy)))
 return math.hypot(x-a[0]-t*ux,y-a[1]-t*uy)
minimum=math.inf;rows=[]
for scale in [1,2]:
 visits=wrong=0;failures={k:0 for k in models}
 for r in o['regions']:
  prefix=r['id'].split('/')[0].split('-');i=int(prefix[1]);subject=prefix[0]=='subject'
  dx,dy=8+112*i,88 if subject else 8;b=boxes[order[i]]
  v=[(b[0],b[1]),(b[2],b[1]),(b[2],b[3]),(b[0],b[3])]
  left,bottom,width,height=r['rect']
  for yy in range(bottom*scale,(bottom+height)*scale):
   for xx in range(left*scale,(left+width)*scale):
    x,y=(xx+.5)/scale-dx,(yy+.5)/scale-dy
    actual=0 if inside(x,y,b) else 255;visits+=1;wrong+=([actual]*3!=r['rgb'])
    minimum=min(minimum,*(distance(x,y,a,v[(j+1)%4]) for j,a in enumerate(v)))
    if subject:
     for name,binding in models.items():failures[name]+=([0 if inside(x,y,boxes[binding[i]]) else 255]*3!=r['rgb'])
 assert visits==14848*scale*scale and wrong==0
 expected=[1344,1216,768,448]
 assert list(failures.values())==[n*scale*scale for n in expected]
 rows.append(dict(dpi=72*scale,visits=visits,oracle_model_mismatches=wrong,wrong_models=failures))
assert minimum==4.25
print(json.dumps(dict(status='Analytic only; no reference or product rendering',minimum_distance_points=minimum,checks=rows),indent=2))
