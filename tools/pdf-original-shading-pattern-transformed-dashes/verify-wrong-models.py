# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import json,ast,hashlib
P=Path(__file__).resolve().parent
o=json.loads((P/'oracle.json').read_text());m=json.loads((P/'model-proof.json').read_text())
# Read only the standalone analytic pixel function; do not execute the self-test driver.
tree=ast.parse((P/'self-test.py').read_text());fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='pixel')
env={'m':m};exec(compile(ast.Module(body=[fn],type_ignores=[]),'analytic-pixel','exec'),env);pixel=env['pixel']
rows=[]
for row in json.loads((P/'reference-renders.json').read_text())['records']:
 b=(P/row['output']).read_bytes();assert hashlib.sha256(b).hexdigest()==row['sha256']
 im=Image.open(P/row['output']).convert('RGBA');s=row['dpi']//72
 for name,model in m['models'].items():
  wrong=0;visits=0
  for reg in o['regions']:
   x,y,w,h=reg['rect']
   for yy in range(y*s,(y+h)*s):
    for xx in range(x*s,(x+w)*s):
     v=im.getpixel((xx,im.height-1-yy));bad=pixel((xx+.5)/s,(yy+.5)/s,name);wrong+=v!=bad;visits+=1
  assert wrong==model['wrong'+str(row['dpi'])] and wrong>0
  rows.append(dict(engine=row['engine'],dpi=row['dpi'],model=name,visits=visits,wrong_against_forbidden_model=wrong))
out=dict(scope='Captured references reject three pre-frozen forbidden shading-pattern transformed stroke models, no new rendering',comparisons=rows)
(P/'captured-wrong-models.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(comparisons=len(rows),all_wrong_models_rejected=True)))
