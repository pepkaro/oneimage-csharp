# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import json,hashlib
P=Path(__file__).resolve().parent
o=json.loads((P/'oracle.json').read_text());p=json.loads((P/'provenance.json').read_text())
assert hashlib.sha256((P/'original.pdf').read_bytes()).hexdigest()==p['pdf']['sha256']
assert hashlib.sha256((P/'oracle.json').read_bytes()).hexdigest()==p['oracle']['sha256']
visits=0
for e in p['selected_expected']:
 b=(P/e['file']).read_bytes();assert hashlib.sha256(b).hexdigest()==e['sha256']
 im=Image.open(P/e['file']).convert('RGBA');s=e['dpi']//72
 assert im.size==(268*s,104*s)
 for reg in o['regions']:
  x,y,w,h=reg['rect'];pixels=im.crop((x*s,(104-y-h)*s,(x+w)*s,(104-y)*s))
  assert all(v==tuple(reg['rgb']+[255]) for v in pixels.get_flattened_data()),reg['name']
  visits+=w*h*s*s
assert visits==30560
print(json.dumps(dict(images=2,probe_visits=visits,wrong=0,rendered=False)))
