# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
p=Path(__file__).resolve().parent
o=json.loads((p/'oracle.json').read_text())
records=json.loads((p/'reference-renders.json').read_text())['records']
assert len(records)==6 and {(r['engine'],r['dpi']) for r in records}=={(e,d) for e in ['pdfium','pdfjs','mupdf'] for d in [72,144]}
prefixes=['escaped-key-plain-call','escaped-key-escaped-call','plain-key-plain-call','plain-key-escaped-call','flat-a','flat-b']
out=[]
for row in records:
 b=(p/row['output']).read_bytes(); assert hashlib.sha256(b).hexdigest()==row['sha256']
 im=Image.open(p/row['output']).convert('RGBA');s=row['dpi']//72
 assert im.size==(o['width']*s,o['height']*s)
 for name,m in o['models'].items():
  wrong=0
  for q in o['regions']:
   x,y,w,h=q['rect'];c=q['rgb']+[255]
   if any(q['name'].startswith(prefixes[i]+'-') for i in m['blank_panels']):c=[255,255,255,255]
   pixels=im.crop((x*s,(o['height']-y-h)*s,(x+w)*s,(o['height']-y)*s))
   wrong+=sum(v!=tuple(c) for v in pixels.get_flattened_data())
  assert wrong==m['wrong'+str(row['dpi'])] and wrong>0
  out.append(dict(engine=row['engine'],dpi=row['dpi'],model=name,wrong=wrong))
(p/'captured-wrong-models.json').write_text(json.dumps(dict(status='captured references compared to frozen incorrect lookup models; not product results',comparisons=out),indent=2)+'\n')
print(json.dumps(dict(comparisons=len(out),all_rejected=True)))
