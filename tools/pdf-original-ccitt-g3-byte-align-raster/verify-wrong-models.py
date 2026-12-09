# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json,re
P=Path(__file__).resolve().parent;o=json.loads((P/'oracle.json').read_text());literal=[[255,0,255,0],[255,255,0,0],[255,255,255,0],[255,0,0,255]]
rows=[]
for a in json.loads((P/'reference-renders.json').read_text())['records']:
 b=(P/a['output']).read_bytes();assert hashlib.sha256(b).hexdigest()==a['sha256'];im=Image.open(P/a['output']).convert('RGBA');s=a['dpi']//72
 for model,expected in [('missing-later-rows',2000),('repeat-first-row',2000),('reverse-rows',2400),('inverse-polarity',6400)]:
  wrong=visits=0
  for g in o['regions']:
   c=g['rgb'][0];m=re.fullmatch(r'p0-r(\d)c(\d)',g['name'])
   if m:
    r,col=map(int,m.groups())
    if model=='missing-later-rows' and r>0:c=255
    if model=='repeat-first-row':c=literal[0][col]
    if model=='reverse-rows':c=literal[3-r][col]
    if model=='inverse-polarity':c=255-literal[r][col]
   x,y,w,h=g['rect'];px=im.crop((x*s,(160-y-h)*s,(x+w)*s,(160-y)*s));wrong+=sum(v!=(c,c,c,255) for v in px.get_flattened_data());visits+=w*h*s*s
  assert wrong==expected*s*s,(model,wrong);rows.append(dict(engine=a['engine'],dpi=a['dpi'],model=model,wrong_against_forbidden_model=wrong,visits=visits))
(P/'captured-wrong-models.json').write_text(json.dumps(dict(scope='Correct saved native captures versus frozen forbidden output models; no extra native renders',comparisons=rows),indent=2)+'\n');print(json.dumps(dict(comparisons=len(rows),all_wrong_models_rejected=True)))
