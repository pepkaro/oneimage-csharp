# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent
o=json.loads((P/'oracle.json').read_text());m=json.loads((P/'model-proof.json').read_text());a=json.loads((P/'analytic-node-check.json').read_text())
rows=[]
for r in json.loads((P/'reference-renders.json').read_text())['records']:
 b=(P/r['output']).read_bytes();assert hashlib.sha256(b).hexdigest()==r['sha256']
 im=Image.open(P/r['output']).convert('RGBA');s=r['dpi']//72
 reg=next(x for x in o['regions'] if x['name']=='p0-continued-patch');x,y,w,h=reg['rect']
 pix=im.crop((x*s,(160-y-h)*s,(x+w)*s,(160-y)*s));wrong=sum(v!=(255,255,255,255) for v in pix.get_flattened_data())
 assert wrong==2560*s*s
 rows.append(dict(engine=r['engine'],dpi=r['dpi'],model='omit-continued-patch',visits=w*h*s*s,wrong_against_forbidden_model=wrong))
 for flag in [1,2]:
  proofs=[q for q in a['edge_choice_model_probes'] if q['dpi']==r['dpi'] and q['flag']==flag];assert len(proofs)==2 and all(not q['covered'] for q in proofs)
  lx,ly=proofs[0]['local_point'];assert proofs[1]['local_point']==[lx,ly]
  xx=int((16+lx)*s);yy=int(ly*s);v=im.getpixel((xx,im.height-1-yy));assert v==(0,0,0,255)
  rows.append(dict(engine=r['engine'],dpi=r['dpi'],model='reuse-wrong-edge-flag'+str(flag),probe_local_point=[lx,ly],model_cover_divisions=[32,64],model_rgb=[255,255,255],captured_rgb=list(v[:3]),wrong_against_forbidden_model=1,scope='One stable interior witness; not a native rendering of the forbidden model'))
out=dict(scope='Saved qualified reference captures reject omission and two wrong-edge interpretations at frozen analytic probes; no additional rendering',comparisons=rows)
(P/'captured-wrong-models.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(comparisons=len(rows),all_wrong_models_rejected=True)))
