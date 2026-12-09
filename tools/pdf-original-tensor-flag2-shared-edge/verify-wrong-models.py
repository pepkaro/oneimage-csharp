# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent;o=json.loads((P/'oracle.json').read_text());a=json.loads((P/'analytic-node-check.json').read_text());rows=[]
for r in json.loads((P/'reference-renders.json').read_text())['records']:
 b=(P/r['output']).read_bytes();assert hashlib.sha256(b).hexdigest()==r['sha256'];im=Image.open(P/r['output']).convert('RGBA');s=r['dpi']//72
 reg=next(x for x in o['regions'] if x['name']=='p0-continued-patch');x,y,w,h=reg['rect'];pix=im.crop((x*s,(136-y-h)*s,(x+w)*s,(136-y)*s));wrong=sum(v!=(255,255,255,255) for v in pix.get_flattened_data());assert wrong==3328*s*s
 rows.append(dict(engine=r['engine'],dpi=r['dpi'],model='omit-continued-patch',visits=w*h*s*s,wrong_against_forbidden_model=wrong))
 for flag,key in [(1,'low'),(3,'high')]:
  proofs=[q for q in a['edge_choice_model_probes'] if q['dpi']==r['dpi'] and q['flag']==flag];assert len(proofs)==2 and all(not q[key]['covered'] for q in proofs);point=proofs[0][key]['point'];assert proofs[1][key]['point']==point;lx,ly=point;v=im.getpixel((int((16+lx)*s),im.height-1-int(ly*s)));assert v==(0,0,0,255)
  rows.append(dict(engine=r['engine'],dpi=r['dpi'],model='reuse-wrong-edge-flag'+str(flag),probe_local_point=point,model_cover_divisions=[32,64],model_rgb=[255,255,255],captured_rgb=list(v[:3]),wrong_against_forbidden_model=1,scope='Saved correct reference capture versus stable analytic wrong-model witness; not another native render'))
out=dict(scope='Qualified saved captures reject omitted continuation and wrong-edge interpretations; zero extra native captures',comparisons=rows);(P/'captured-wrong-models.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(comparisons=len(rows),all_wrong_models_rejected=True)))
