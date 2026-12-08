# SPDX-License-Identifier: MIT
from pathlib import Path
import json
from PIL import Image
p=Path(__file__).resolve().parent;o=json.loads((p/'oracle.json').read_text());raw=json.loads((p/'ccitt-payload.json').read_text())['rows_top_down']
models=['last-row-first-byte-only','reversed-byte-bit-order','inverted-decoded-polarity','omit-counted-image'];proof={r['dpi']:r['wrong_models'] for r in json.loads((p/'model-proof.json').read_text())['checks']}
g=json.loads((p/'reference-grading.json').read_text());assert g['agreement'] and len(g['records'])==6
rows=[]
for r in g['records']:
 s=r['dpi']//72;im=Image.open(p/r['output']).convert('RGBA');assert im.size==(336*s,208*s) and r['wrong']==0
 wrong={n:0 for n in models}
 for reg in o['regions']:
  if not reg['id'].startswith('counted/row-'):continue
  x,y,w,h=reg['rect']
  for yy in range(y*s,(y+h)*s):
   for xx in range(x*s,(x+w)*s):
    X=(xx+.5)/s;Y=(yy+.5)/s;row=3-int((Y-120)//16);col=int((X-16)//4);bit=int(raw[row][col])
    values={n:bit for n in models}
    if row==3 and col>=8:values['last-row-first-byte-only']=1
    values['reversed-byte-bit-order']=int(raw[row][(col&~7)+(7-(col&7))]);values['inverted-decoded-polarity']=1-bit
    pixel=im.getpixel((xx,208*s-1-yy))
    for n,v in values.items():
     expected=(0,0,255,255) if n=='omit-counted-image' else (255,255,255,255) if v else (0,0,0,255)
     wrong[n]+=pixel!=expected
 assert wrong==proof[r['dpi']] and all(wrong.values()),(r,wrong)
 rows.append({'engine':r['engine'],'dpi':r['dpi'],'wrong_model_mismatches':wrong})
out={'records':rows,'models_rejected':24,'scope':'Four frozen wrong-result models on actual agreed counted-image interiors; no extra renders. Ignoring EndOfBlock is not a discriminator and earns no branch claim.'}
(p/'captured-wrong-models.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
