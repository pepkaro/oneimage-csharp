# SPDX-License-Identifier: MIT
# Independently specified literal rectangle layers. No PDF or font decoder.
from pathlib import Path
import json,math
p=Path(__file__).resolve().parent;o=json.loads((p/'oracle.json').read_text())
W=(255,255,255);R=(255,0,0);B=(0,0,255);G=(0,255,0)
MODELS=['omit-fill','omit-stroke','omit-text-clip','stroke-expanded-clip','clip-before-stroke']
def inside(x,y,r):return r[0]<x<r[2] and r[1]<y<r[3]
def paint(x,y,model='correct'):
 if inside(x,y,[624,96,632,104]):return (0,0,0)
 panel=int(x//160);x-=panel*160
 if panel not in range(4):return W
 m=model if panel==0 else 'correct';c=W
 if m=='omit-fill':
  if inside(x,y,[44,28,76,68]) and not inside(x,y,[52,36,68,60]):c=R
 elif m=='omit-stroke':
  if inside(x,y,[48,32,72,64]):c=B
 else:
  if inside(x,y,[44,28,76,68]):c=R
  if inside(x,y,[52,36,68,60]):c=B
  if m=='clip-before-stroke' and not inside(x,y,[48,32,72,64]):c=W
 clip=[48,32,72,64]
 if panel==3 or m=='omit-text-clip':clip=[0,0,160,112]
 if m=='stroke-expanded-clip':clip=[44,28,76,68]
 if inside(x,y,[32,20,60,80]) and inside(x,y,clip):c=G
 return c
rows=[];minimum=math.inf
for s in [1,2]:
 visits=bad=0;wrong={m:0 for m in MODELS}
 for r in o['regions']:
  a,b,w,h=r['rect']
  for yy in range(b*s,(b+h)*s):
   for xx in range(a*s,(a+w)*s):
    x,y=(xx+.5)/s,(yy+.5)/s;visits+=1;bad+=(paint(x,y)!=tuple(r['rgb']))
    for m in MODELS:wrong[m]+=(paint(x,y,m)!=tuple(r['rgb']))
    if not r['id'].startswith('page/'):
     u=x-int(x//160)*160
     for l,bot,right,top in [[44,28,76,68],[52,36,68,60],[48,32,60,64],[32,20,60,80]]:
      minimum=min(minimum,math.hypot(u-max(l,min(u,right)),y-bot),math.hypot(u-max(l,min(u,right)),y-top),math.hypot(u-l,y-max(bot,min(y,top))),math.hypot(u-right,y-max(bot,min(y,top))))
 assert bad==0 and all(wrong.values())
 rows.append(dict(dpi=72*s,visits=visits,oracle_model_mismatches=bad,wrong_models=wrong))
assert minimum>=1.25
print(json.dumps(dict(status='Analytic only; not rendering',glyph_box=[48,32,24,32],line_width=8,miter_join=0,outer_stroke_box=[44,28,32,40],retained_blue_core=[52,36,16,24],later_paint=[32,20,28,60],clipped_green=[48,32,12,32],minimum_boundary_clearance_points=minimum,checks=rows),indent=2))
