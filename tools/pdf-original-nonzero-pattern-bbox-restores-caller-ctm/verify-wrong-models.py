# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import json,hashlib
p=Path(__file__).resolve().parent;o=json.loads((p/'oracle.json').read_text());rows=json.loads((p/'reference-renders.json').read_text())['records']
assert len(rows)==6 and {(r['engine'],r['dpi']) for r in rows}=={(e,d) for e in ['pdfium','pdfjs','mupdf'] for d in [72,144]}
colors=[[0,0,0],[255,0,0],[0,255,0],[0,0,255]]
def expected(x,y,shift):
 if 16<=x<40 and 148<=y<156:return [0,0,0,255]
 for panel,b in enumerate([16,96,176]):
  if b<=x<b+64 and 64<=y<128:return colors[(int((y-6)//8)%2)*2+int((x-4)//8)%2]+[255]
  dx,dy=shift if panel==0 else (0,0)
  if b+8+dx<=x<b+48+dx and 32+dy<=y<40+dy:return [0,0,0,255]
 return [255,255,255,255]
out=[]
for row in rows:
 f=p/row['output'];assert hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256'];im=Image.open(f).convert('RGBA');s=row['dpi']//72
 for name,model in o['models'].items():
  wrong=0
  for q in o['regions']:
   x,y,w,h=q['rect']
   for yy in range(y*s,(y+h)*s):
    for xx in range(x*s,(x+w)*s):wrong+=im.getpixel((xx,im.height-1-yy))!=tuple(expected((xx+.5)/s,(yy+.5)/s,model['subject_marker_shift']))
  assert wrong==model['wrong'+str(row['dpi'])] and wrong>0
  out.append(dict(engine=row['engine'],dpi=row['dpi'],model=name,wrong=wrong))
(p/'captured-wrong-models.json').write_text(json.dumps(dict(status='Frozen forbidden caller-marker drift models compared with captured references; no defect attribution',comparisons=out),indent=2)+'\n');print(json.dumps(dict(comparisons=len(out),all_rejected=True)))
