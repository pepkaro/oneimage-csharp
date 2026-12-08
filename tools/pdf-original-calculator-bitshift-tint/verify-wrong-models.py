# SPDX-License-Identifier: MIT
from pathlib import Path
import json
from PIL import Image
p=Path(__file__).resolve().parent
o=json.loads((p/'oracle.json').read_text())
models=['reverse-shift-direction','omit-shift','use-positive-right-shift','omit-subject-paint']
proof={r['dpi']:r['wrong_models'] for r in json.loads((p/'model-proof.json').read_text())['checks']}
grading=json.loads((p/'reference-grading.json').read_text());assert grading['agreement'] and len(grading['records'])==6
rows=[]
for r in grading['records']:
 s=r['dpi']//72;im=Image.open(p/r['output']).convert('RGBA');wrong={n:0 for n in models}
 assert im.size==(384*s,256*s) and r['wrong']==0
 for reg in o['regions']:
  if not reg['id'].startswith('bitshift-subject/'):continue
  x,y,w,h=reg['rect'];col=(x-24)//88;left=col<2;t=.25 if col%2==0 else .5;a=int((8 if left else 32)*t);amt=3 if left else -2
  predictions={'reverse-shift-direction':a>>amt if amt>0 else a<<-amt,'omit-shift':a,'use-positive-right-shift':a<<abs(amt)}
  expected={n:([255,255,255,255] if v>=(32 if left else 4) else [0,0,0,255]) for n,v in predictions.items()}
  expected['omit-subject-paint']=[0,0,255,255]
  for yy in range(y*s,(y+h)*s):
   for xx in range(x*s,(x+w)*s):
    pixel=im.getpixel((xx,256*s-1-yy))
    for n in models:wrong[n]+=pixel!=tuple(expected[n])
 assert wrong==proof[r['dpi']] and all(wrong.values()),(r,wrong)
 rows.append({'engine':r['engine'],'dpi':r['dpi'],'wrong_model_mismatches':wrong})
out={'records':rows,'models_rejected':len(rows)*len(models),'scope':'Frozen wrong-result models compared with actual qualified subject interiors; no new renders'}
(p/'captured-wrong-models.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
