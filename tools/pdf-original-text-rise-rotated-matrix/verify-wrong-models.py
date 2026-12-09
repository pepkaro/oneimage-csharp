# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent;o=json.loads((P/'oracle.json').read_text());rows=[]
controls=[[196,24,8,16],[196,48,8,16],[208,72,8,16],[336,24,8,16],[336,48,8,16],[336,72,8,16],[452,24,8,16],[452,48,8,16],[464,72,8,16],[8,112,16,8]]
models={'ignored-rise':([[80,24,8,16],[80,48,8,16],[80,72,8,16]],192),'page-y-rise':([[80,36,8,16],[80,60,8,16],[80,72,8,16]],120),'cumulative-rise':([[68,24,8,16],[56,48,8,16],[56,72,8,16]],192)}
for r in json.loads((P/'reference-renders.json').read_text())['records']:
 b=(P/r['output']).read_bytes();assert hashlib.sha256(b).hexdigest()==r['sha256'];im=Image.open(P/r['output']).convert('RGBA');s=r['dpi']//72
 for model,(rects,expected) in models.items():
  visits=wrong=0
  for g in o['regions']:
   x,y,w,h=g['rect']
   for yy in range(y*s,(y+h)*s):
    for xx in range(x*s,(x+w)*s):
     px=(xx+.5)/s;py=(yy+.5)/s;c=0 if any(a<=px<a+w and b<=py<b+h for a,b,w,h in rects+controls) else 255
     wrong+=im.getpixel((xx,128*s-1-yy))!=(c,c,c,255);visits+=1
  assert wrong==expected*s*s,(model,wrong,expected*s*s);rows.append(dict(engine=r['engine'],dpi=r['dpi'],model=model,visits=visits,wrong_against_forbidden_model=wrong))
out=dict(scope='Correct saved captures scored against literal forbidden rise mappings; no extra native renders',comparisons=rows);(P/'captured-wrong-models.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(comparisons=len(rows),all_wrong_models_rejected=True)))
