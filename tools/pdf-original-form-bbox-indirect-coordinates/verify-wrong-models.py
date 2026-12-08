# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
p=Path(__file__).resolve().parent;o=json.loads((p/'oracle.json').read_text());proof=json.loads((p/'model-proof.json').read_text());assert json.loads((p/'reference-grading.json').read_text())['agreement']
rows=json.loads((p/'reference-renders.json').read_text())['records'];assert len(rows)==6;out=[]
def inside(x,y,a,b,c,d):return a<=x<c and b<=y<d
for row in rows:
 f=p/row['output'];assert hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256'];im=Image.open(f).convert('RGBA');s=row['dpi']//72;assert im.size==(384*s,128*s)
 for m in proof['models']:
  wrong=0
  for i,panel in enumerate(o['panels']):
   b=m['bbox_prediction'] if panel['kind']=='indirect-coordinates' else o['bbox']
   for r in o['regions'][i*12:(i+1)*12]:
    x,y,w,h=r['rect']
    for yy in range(y*s,(y+h)*s):
     for xx in range(x*s,(x+w)*s):
      u=(xx+.5)/s-panel['x'];v=(yy+.5)/s-panel['y'];ink=inside(u,v,64,8,76,20) or inside(u,v,0,0,64,64) and inside(u,v,*b);predicted=(0,0,0,255) if ink else (255,255,255,255);wrong+=im.getpixel((xx,128*s-1-yy))!=predicted
  expected=next(r['wrong'] for r in m['rows'] if r['dpi']==row['dpi']);assert wrong==expected and wrong>0;out.append(dict(engine=row['engine'],dpi=row['dpi'],model=m['model'],wrong=wrong))
(p/'captured-wrong-models.json').write_text(json.dumps(dict(records=out,models_rejected=True,scope='Wrong predictions compared to saved captured interiors; no new renders/corpus cases'),indent=2)+'\n');print(json.dumps(dict(comparisons=len(out),models_rejected=True)))
