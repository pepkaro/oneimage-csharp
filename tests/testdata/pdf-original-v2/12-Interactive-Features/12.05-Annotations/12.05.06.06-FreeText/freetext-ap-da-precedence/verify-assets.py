# SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib,json
from PIL import Image
p=Path(__file__).resolve().parent;m=json.loads((p/'manifest.json').read_text());repo=p
while not (repo/'tests/OneImage.Pdf.Tests/FreeTextAppearancePrecedenceTests.cs').is_file():
 if repo.parent==repo:raise RuntimeError('Run from a complete review checkout')
 repo=repo.parent
for f in m['files']:
 b=(repo/f['path']).read_bytes();assert len(b)==f['bytes'] and hashlib.sha256(b).hexdigest()==f['sha256'],f['path']
o=json.loads((p/'oracle.json').read_text())
for dpi in [72,144]:
 s=dpi//72
 for ann in ['on','off']:
  with Image.open(p/f'expected-{dpi}-annotations-{ann}.png') as im:
   assert im.size==(240*s,120*s);pix=im.convert('RGBA').load();visits=wrong=0
   for r in o['regions']:
    l,b,w,h=r['rect'];col=(255,255,255,255) if ann=='off' and r['annotation_paint'] else tuple(r['rgb'])+(255,)
    for y in range(b*s,(b+h)*s):
     for x in range(l*s,(l+w)*s):
      visits+=1;wrong+=pix[x,120*s-1-y]!=col
   assert visits==1712*s*s and wrong==0
   print(json.dumps({'scope':'committed expected image rescore, not a fresh renderer run','dpi':dpi,'annotations':ann,'visits':visits,'wrong':wrong}))
print(json.dumps({'hashCheckedFiles':len(m['files']),'freshRenders':0,'productExecutions':0}))
