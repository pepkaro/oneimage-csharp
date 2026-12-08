# SPDX-License-Identifier: MIT
# Independent flat rectangle model, not a PDF renderer.
from pathlib import Path
import json,math
p=Path(__file__).resolve().parent;o=json.loads((p/'oracle.json').read_text())
ORIGINS=[[16,44,72],[16,36,56],[16,44,72],[16,44,72]]
MODELS=['scale-Tc-with-fontmatrix','omit-Tc','normalize-Type3-width','omit-subject']
def inside(x,y,r):return r[0]<x<r[0]+r[2] and r[1]<y<r[1]+r[3]
def paint(x,y,model='correct'):
 if inside(x,y,[564,64,4,4]):return 0
 for panel in range(4):
  origins=ORIGINS[panel]
  if panel==0:
   if model=='scale-Tc-with-fontmatrix':origins=[16,52,88]
   elif model=='omit-Tc':origins=[16,36,56]
   elif model=='normalize-Type3-width':origins=[16,34,52]
   elif model=='omit-subject':origins=[]
  if any(inside(x,y,[144*panel+a,32,16,8]) for a in origins):return 0
 return 255
minimum=math.inf;rows=[]
for s in [1,2]:
 visits=bad=0;wrong={n:0 for n in MODELS}
 for r in o['regions']:
  x,y,w,hh=r['rect']
  for yy in range(y*s,(y+hh)*s):
   for xx in range(x*s,(x+w)*s):
    X,Y=(xx+.5)/s,(yy+.5)/s;visits+=1;bad+=([paint(X,Y)]*3!=r['rgb'])
    for n in MODELS:wrong[n]+=([paint(X,Y,n)]*3!=r['rgb'])
    if not r['id'].startswith('page/'):
     for panel,origins in enumerate(ORIGINS):
      for a in origins:
       left,bottom,right,top=144*panel+a,32,144*panel+a+16,40
       minimum=min(minimum,math.hypot(X-max(left,min(X,right)),Y-bottom),math.hypot(X-max(left,min(X,right)),Y-top),math.hypot(X-left,Y-max(bottom,min(Y,top))),math.hypot(X-right,Y-max(bottom,min(Y,top))))
 assert visits==5764*s*s and bad==0 and all(wrong.values())
 rows.append(dict(dpi=72*s,visits=visits,oracle_model_mismatches=bad,wrong_models=wrong))
assert minimum==1.25
print(json.dumps(dict(status='Analytic only; not rendering',FontMatrix=[.002,0,0,.001,0,0],width=500,font_size=20,Tc=8,scaled_width=20,advance=28,subject_origins=[16,44,72],zero_Tc_origins=[16,36,56],glyph_rectangles=[[x,32,16,8] for x in [16,44,72]],minimum_glyph_outline_clearance_points=minimum,checks=rows),indent=2))
