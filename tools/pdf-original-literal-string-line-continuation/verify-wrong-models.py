# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import json,hashlib
p=Path(__file__).resolve().parent;o=json.loads((p/'oracle.json').read_text());rows=json.loads((p/'reference-renders.json').read_text())['records']
assert len(rows)==6 and {(r['engine'],r['dpi']) for r in rows}=={(e,d) for e in ['pdfium','pdfjs','mupdf'] for d in [72,144]}
def ink(x,y,pos):
 if 16<=x<40 and 176<=y<184:return True
 for yy in [24,80,136]:
  for panel,base in enumerate([16,144,272]):
   for dx in pos if panel==0 else [0,24,48]:
    if base+dx<=x<base+dx+16 and yy<=y<yy+16:return True
 return False
out=[]
for r in rows:
 f=p/r['output'];assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256'];im=Image.open(f).convert('RGBA');s=r['dpi']//72
 for name,m in o['models'].items():
  wrong=0
  for q in o['regions']:
   x,y,w,h=q['rect']
   for yy in range(y*s,(y+h)*s):
    for xx in range(x*s,(x+w)*s):
     v=0 if ink((xx+.5)/s,(yy+.5)/s,m['subject_offsets']) else 255
     wrong+=im.getpixel((xx,im.height-1-yy))!=(v,v,v,255)
  assert wrong==m['wrong'+str(r['dpi'])] and wrong>0
  out.append(dict(engine=r['engine'],dpi=r['dpi'],model=name,wrong=wrong))
(p/'captured-wrong-models.json').write_text(json.dumps(dict(status='Frozen incorrect line continuation models compared with captured references; not product results',comparisons=out),indent=2)+'\n');print(json.dumps(dict(comparisons=len(out),all_rejected=True)))
