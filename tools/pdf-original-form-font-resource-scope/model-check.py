# SPDX-License-Identifier: MIT
# Independent fixed rectangle oracle; no PDF renderer/font decoder.
from pathlib import Path
import json,math
p=Path(__file__).resolve().parent;o=json.loads((p/'oracle.json').read_text())
G={'A':[[0,0,4,24],[0,0,16,4]],'B':[[0,20,24,4],[20,0,4,24]],'C':[[8,0,4,24],[0,8,24,4]]}
X=[16,104,192,280];CORRECT=['A','B','A','C'];MODELS={'global-page-font':['C']*4,'first-font-reused':['A']*4,'second-form-reused-for-third':['A','B','B','C'],'second-form-uses-page-font':['A','C','A','C']}
def inside(x,y,r):return r[0]<x<r[0]+r[2] and r[1]<y<r[1]+r[3]
def paint(x,y,model='correct'):
 if inside(x,y,[1140,80,4,4]):return 0
 for panel in range(3):
  kinds=MODELS[model] if panel==0 and model!='correct' else CORRECT
  for kind,origin in zip(kinds,X):
   if any(inside(x-panel*384-origin,y-32,r) for r in G[kind]):return 0
 return 255
minimum=math.inf;rows=[]
for s in [1,2]:
 visits=bad=0;wrong={n:0 for n in MODELS}
 for r in o['regions']:
  a,b,w,hh=r['rect']
  for yy in range(b*s,(b+hh)*s):
   for xx in range(a*s,(a+w)*s):
    x,y=(xx+.5)/s,(yy+.5)/s;visits+=1;bad+=([paint(x,y)]*3!=r['rgb'])
    for n in MODELS:wrong[n]+=([paint(x,y,n)]*3!=r['rgb'])
    if not r['id'].startswith('page/'):
     for panel in range(3):
      for kind,origin in zip(CORRECT,X):
       for l,bot,rw,rh in G[kind]:
        left,bottom,right,top=panel*384+origin+l,32+bot,panel*384+origin+l+rw,32+bot+rh
        minimum=min(minimum,math.hypot(x-max(left,min(x,right)),y-bottom),math.hypot(x-max(left,min(x,right)),y-top),math.hypot(x-left,y-max(bottom,min(y,top))),math.hypot(x-right,y-max(bottom,min(y,top))))
 assert visits==5412*s*s and bad==0 and all(wrong.values())
 rows.append(dict(dpi=72*s,visits=visits,oracle_model_mismatches=bad,wrong_models=wrong))
assert minimum==1.25
print(json.dumps(dict(status='Analytic only; not rendering',font_alias='Glyph',form_font_objects=[7,8],page_font_object=9,sequence=CORRECT,origins=[[x,32] for x in X],flat_glyph_rectangles=G,font_size=32,font_matrix=[.001,0,0,.001,0,0],minimum_outline_clearance_points=minimum,checks=rows),indent=2))
