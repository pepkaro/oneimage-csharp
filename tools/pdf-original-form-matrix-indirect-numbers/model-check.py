# SPDX-License-Identifier: MIT
# Analytic flat geometry model only; not a PDF renderer.
from pathlib import Path
import json,math
p=Path(__file__).resolve().parent;o=json.loads((p/'oracle.json').read_text())
labels=['direct-control','array-object-control','indirect-numbers','identity-control','flat-control']
shapes={'scaled':[[32,16,48,8],[32,24,16,16]],'identity':[[8,8,24,8],[8,16,8,16]],'no-translation':[[16,8,48,8],[16,16,16,16]],'empty':[]}
polygons={'scaled':[(32,16),(80,16),(80,24),(48,24),(48,40),(32,40)],'identity':[(8,8),(32,8),(32,16),(16,16),(16,32),(8,32)]}
names=['ignore-indirect-numbers','ignore-array-control','drop-subject-translation','omit-subject']
def inside(x,y,r):return r[0]<x<r[0]+r[2] and r[1]<y<r[1]+r[3]
def paint(x,y,model='correct'):
 if inside(x,y,[548,56,4,4]):return 0
 for panel in range(5):
  kind='identity' if panel==3 else 'scaled'
  if panel==2:
   if model=='ignore-indirect-numbers':kind='identity'
   elif model=='drop-subject-translation':kind='no-translation'
   elif model=='omit-subject':kind='empty'
  if panel==1 and model=='ignore-array-control':kind='identity'
  if any(inside(x-panel*112,y,r) for r in shapes[kind]):return 0
 return 255
def distance(x,y,a,b):
 dx,dy=b[0]-a[0],b[1]-a[1];t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy)))
 return math.hypot(x-a[0]-t*dx,y-a[1]-t*dy)
minimum=math.inf;rows=[]
for scale in [1,2]:
 visits=bad=0;wrong={n:0 for n in names}
 for r in o['regions']:
  left,bottom,width,height=r['rect']
  for yy in range(bottom*scale,(bottom+height)*scale):
   for xx in range(left*scale,(left+width)*scale):
    x,y=(xx+.5)/scale,(yy+.5)/scale;visits+=1;bad+=([paint(x,y)]*3!=r['rgb'])
    for n in names:wrong[n]+=([paint(x,y,n)]*3!=r['rgb'])
    if not r['id'].startswith('page/'):
     panel=labels.index(r['id'].split('/')[0]);poly=polygons['identity' if panel==3 else 'scaled']
     minimum=min(minimum,*(distance(x-panel*112,y,a,poly[(i+1)%len(poly)]) for i,a in enumerate(poly)))
 assert visits==6584*scale*scale and bad==0 and all(wrong.values())
 rows.append(dict(dpi=72*scale,visits=visits,oracle_model_mismatches=bad,wrong_models=wrong))
assert minimum==2.25
print(json.dumps(dict(status='Analytic only; not PDF/product rendering',matrix=[2,0,0,1,16,8],untransformed_rectangles=[[8,8,24,8],[8,16,8,16]],independent_transformed_rectangles=shapes['scaled'],minimum_finite_outline_clearance_points=minimum,checks=rows),indent=2))
