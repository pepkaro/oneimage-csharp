# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import json,hashlib
p=Path(__file__).resolve().parent;o=json.loads((p/'oracle.json').read_text());rows=json.loads((p/'reference-renders.json').read_text())['records']
assert len(rows)==6 and {(r['engine'],r['dpi']) for r in rows}=={(e,d) for e in ['pdfium','pdfjs','mupdf'] for d in [72,144]}
out=[]
for row in rows:
 f=p/row['output'];assert hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256'];im=Image.open(f).convert('RGBA');s=row['dpi']//72
 for name,model in o['models'].items():
  wrong=0
  for i,r in enumerate(o['regions']):
   c=model['panel_overrides'].get(str(i),r['rgb']) if i<8 else r['rgb'];x,y,w,h=r['rect']
   px=im.crop((x*s,(128-y-h)*s,(x+w)*s,(128-y)*s));wrong+=sum(v!=tuple(c+[255]) for v in px.get_flattened_data())
  assert wrong==model['wrong'+str(row['dpi'])] and wrong>0
  out.append(dict(engine=row['engine'],dpi=row['dpi'],model=name,wrong=wrong))
(p/'captured-wrong-models.json').write_text(json.dumps(dict(status='Frozen incorrect nested resource-scope models compared with captured references; not product results',comparisons=out),indent=2)+'\n');print(json.dumps(dict(comparisons=len(out),all_rejected=True)))
