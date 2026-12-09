# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent;o=json.loads((P/'oracle.json').read_text());rows=[]
for r in json.loads((P/'reference-renders.json').read_text())['records']:
 b=(P/r['output']).read_bytes();assert hashlib.sha256(b).hexdigest()==r['sha256'];im=Image.open(P/r['output']).convert('RGBA');s=r['dpi']//72
 for model,regs,expected in [('omit-inline',[g for g in o['regions'] if g['name'].startswith(('p0-r','p1-r')) and g['name'][4].isdigit()],1024),('omit-following',[g for g in o['regions'] if g['name'] in ['p0-following-paint','p1-following-paint']],448),('reverse-inline-rows',[g for g in o['regions'] if g['name'].startswith(('p0-r','p1-r')) and g['name'][4].isdigit()],1024)]:
  visits=wrong=0
  for g in regs:
   x,y,w,h=g['rect'];rgb=[255,255,255] if model!='reverse-inline-rows' else next(t['rgb'] for t in o['regions'] if t['name']==g['name'][:4]+str(3-int(g['name'][4]))+g['name'][5:])
   px=im.crop((x*s,(144-y-h)*s,(x+w)*s,(144-y)*s));wrong+=sum(v!=tuple(rgb+[255]) for v in px.get_flattened_data());visits+=w*h*s*s
  assert wrong==expected*s*s,(model,wrong,expected*s*s);rows.append(dict(engine=r['engine'],dpi=r['dpi'],model=model,visits=visits,wrong_against_forbidden_model=wrong))
out=dict(scope='Qualified correct saved captures versus literal omission/reversed-row models; no extra native renders',comparisons=rows);(P/'captured-wrong-models.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(comparisons=len(rows),all_wrong_models_rejected=True)))
