# SPDX-License-Identifier: MIT
# Independent literal rectangle model only; no PDF/font decoding.
from pathlib import Path
import json,math
p=Path(__file__).resolve().parent;o=json.loads((p/'oracle.json').read_text())
MODELS={'Tw-in-page-x':[72,40],'omit-Tw':[64,40],'reverse-Tw-sign':[64,32],'Tw-after-every-glyph':[64,56]}
def rects(x,y):return [[x-24,y,24,4],[x-4,y,4,16]]
def inside(x,y,r):return r[0]<x<r[0]+r[2] and r[1]<y<r[1]+r[3]
def paint(x,y,model='correct'):
 if inside(x,y,[500,96,4,4]):return 0
 for panel in range(4):
  second=[64,40 if panel==1 else 48]
  if panel==0 and model!='correct':second=MODELS[model]
  for ox,oy in [[64,16],second]:
   if any(inside(x-panel*128,y,r) for r in rects(ox,oy)):return 0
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
     for panel in range(4):
      for ox,oy in [[64,16],[64,40 if panel==1 else 48]]:
       for l,bot,rw,rh in rects(panel*128+ox,oy):
        right,top=l+rw,bot+rh
        minimum=min(minimum,math.hypot(x-max(l,min(x,right)),y-bot),math.hypot(x-max(l,min(x,right)),y-top),math.hypot(x-l,y-max(bot,min(y,top))),math.hypot(x-right,y-max(bot,min(y,top))))
 assert visits==9732*s*s and bad==0 and all(wrong.values())
 rows.append(dict(dpi=72*s,visits=visits,oracle_model_mismatches=bad,wrong_models=wrong))
assert minimum==1.25
print(json.dumps(dict(status='Analytic only; not rendering',font_size=32,width_A=500,width_space=250,font_matrix=[.001,0,0,.001,0,0],Tc=0,Tw=8,Tz=100,writing_mode=0,text_matrix=[0,1,-1,0,64,16],text_displacement_to_second_A=32,user_displacement_to_second_A=[0,32],subject_origins=[[64,16],[64,48]],zero_Tw_origins=[[64,16],[64,40]],minimum_outline_clearance_points=minimum,checks=rows),indent=2))
