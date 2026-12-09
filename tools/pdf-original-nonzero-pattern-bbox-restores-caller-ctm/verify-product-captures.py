# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import json,hashlib,sys
root=Path(__file__).resolve().parent
captures=Path(sys.argv[1]) if len(sys.argv)>1 else root/'product-captures'
o=json.loads((root/'oracle.json').read_text());rows=[]
for dpi in [72,144]:
 f=captures/f'nonzero-pattern-bbox-restores-caller-ctm-{dpi}.rgba';b=f.read_bytes();m=json.loads(f.with_suffix('.json').read_text());assert hashlib.sha256(b).hexdigest()==m['sha256'];s=dpi//72;assert (m['width'],m['height'])==(o['width']*s,o['height']*s)
 im=Image.frombytes('RGBA',(m['width'],m['height']),b);rr=[]
 for q in o['regions']:
  x,y,w,h=q['rect'];pixels=im.crop((x*s,(o['height']-y-h)*s,(x+w)*s,(o['height']-y)*s));wrong=sum(c!=tuple(q['rgb']+[255]) for c in pixels.get_flattened_data());rr.append({'name':q['name'],'visits':w*h*s*s,'wrong':wrong})
 png=f.with_suffix('.png');im.save(png);rows.append({'dpi':dpi,'width':m['width'],'height':m['height'],'rgba_sha256':m['sha256'],'png_sha256':hashlib.sha256(png.read_bytes()).hexdigest(),'visits':sum(r['visits'] for r in rr),'wrong':sum(r['wrong'] for r in rr),'regions':rr});assert rows[-1]['wrong']==0
out={'records':rows,'all_pass':True,'total_visits':sum(r['visits'] for r in rows),'scope':'Independent literal interior and alpha check of saved product RGBA; no rerender'}
(root/'product-grading.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({'captures':2,'visits':out['total_visits'],'wrong':0}))
