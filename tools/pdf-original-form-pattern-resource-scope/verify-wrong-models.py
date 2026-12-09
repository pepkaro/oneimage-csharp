# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
p=Path(__file__).resolve().parent;o=json.loads((p/'oracle.json').read_text())
rows=json.loads((p/'reference-renders.json').read_text())['records']
assert len(rows)==6 and {(r['engine'],r['dpi']) for r in rows}=={(e,d) for e in ['pdfium','pdfjs','mupdf'] for d in [72,144]}
names=['page-before','form-a-first','form-b','form-a-repeat','page-after','flat-a','flat-b','flat-c'];xs=[16,96,176,256,336,416,496,576]
def black(kind,x,y):
 u=x%16;v=y%16
 return u<8 if kind=='a' else v<8 if kind=='b' else (u<8)==(v<8)
out=[]
for row in rows:
 b=(p/row['output']).read_bytes();assert hashlib.sha256(b).hexdigest()==row['sha256']
 im=Image.open(p/row['output']).convert('RGBA');s=row['dpi']//72
 assert im.size==(o['width']*s,o['height']*s)
 for name,m in o['models'].items():
  wrong=0
  for q in o['regions']:
   x,y,w,h=q['rect'];c=q['rgb']+[255]
   for i,k in m['substitutions'].items():
    i=int(i)
    if q['name'].startswith(names[i]+'-cell-'):
     v=0 if black(k,x-xs[i]+.5,y-32+.5) else 255;c=[v,v,v,255]
   pixels=im.crop((x*s,(o['height']-y-h)*s,(x+w)*s,(o['height']-y)*s))
   wrong+=sum(v!=tuple(c) for v in pixels.get_flattened_data())
  assert wrong==m['wrong'+str(row['dpi'])] and wrong>0
  out.append(dict(engine=row['engine'],dpi=row['dpi'],model=name,wrong=wrong))
(p/'captured-wrong-models.json').write_text(json.dumps(dict(status='captured references compared with frozen incorrect scope models; not product results',comparisons=out),indent=2)+'\n')
print(json.dumps(dict(comparisons=len(out),all_rejected=True)))
