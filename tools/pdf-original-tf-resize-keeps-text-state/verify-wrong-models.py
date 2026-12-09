# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
p=Path(__file__).resolve().parent;o=json.loads((p/'oracle.json').read_text())
rows=json.loads((p/'reference-renders.json').read_text())['records']
assert len(rows)==6 and {(r['engine'],r['dpi']) for r in rows}=={(e,d) for e in ['pdfium','pdfjs','mupdf'] for d in [72,144]}
def ink(x,y,positions):
 if 16<=x<40 and 112<=y<120:return True
 for panel,base in enumerate([16,144,272]):
  pos=positions if panel==0 else [0,26,72]
  for at,size in zip(pos,[20,40,20]):
   if base+at<=x<base+at+size and 32<=y<32+size:return True
 return False
out=[]
for row in rows:
 b=(p/row['output']).read_bytes();assert hashlib.sha256(b).hexdigest()==row['sha256']
 im=Image.open(p/row['output']).convert('RGBA');s=row['dpi']//72
 assert im.size==(o['width']*s,o['height']*s)
 for name,m in o['models'].items():
  wrong=0
  for q in o['regions']:
   x,y,w,h=q['rect']
   for yy in range(y*s,(y+h)*s):
    for xx in range(x*s,(x+w)*s):
     v=0 if ink((xx+.5)/s,(yy+.5)/s,m['subject_origins']) else 255
     wrong+=im.getpixel((xx,im.height-1-yy))!=(v,v,v,255)
  assert wrong==m['wrong'+str(row['dpi'])] and wrong>0
  out.append(dict(engine=row['engine'],dpi=row['dpi'],model=name,wrong=wrong))
(p/'captured-wrong-models.json').write_text(json.dumps(dict(status='captured references compared with frozen incorrect Tf state models; not product results',comparisons=out),indent=2)+'\n')
print(json.dumps(dict(comparisons=len(out),all_rejected=True)))
