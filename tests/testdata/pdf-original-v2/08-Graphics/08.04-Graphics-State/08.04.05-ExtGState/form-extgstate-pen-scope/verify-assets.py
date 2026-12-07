# SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib,json,math
from PIL import Image
p=Path(__file__).resolve().parent
m=json.loads((p/'manifest.json').read_text())
repo=p
while not (repo/'tests/OneImage.Pdf.Tests/FormExtGStatePenScopeTests.cs').is_file():
 if repo.parent==repo:raise RuntimeError('Run from a complete review checkout')
 repo=repo.parent
for x in m['files']:
 b=(repo/x['path']).read_bytes()
 assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'],x['path']
o=json.loads((p/'oracle.json').read_text())
for dpi in [72,144]:
 s=dpi//72
 with Image.open(p/f'expected-{dpi}.png') as im:
  assert im.size==(256*s,224*s)
  pix=im.convert('RGBA').load();visits=wrong=0
  for r in o['regions']:
   l,b,w,h=r['rect'];t=b+h
   for y in range(math.ceil((224-t)*s-.5),math.ceil((224-b)*s-.5)):
    for x in range(math.ceil(l*s-.5),math.ceil((l+w)*s-.5)):
     visits+=1
     if pix[x,y]!=tuple(r['rgb'])+(255,):wrong+=1
  assert visits==6096*s*s and wrong==0
  print(json.dumps({'scope':'committed expected image rescore, not a fresh renderer run','dpi':dpi,'visits':visits,'wrong':wrong}))
print(json.dumps({'hashCheckedFiles':len(m['files']),'freshRenders':0,'productExecutions':0}))
