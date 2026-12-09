# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 2094, 'sha256': '7a23ccdf7e8afcbe937f8450b1e907b7cb27bacb4807fe77a01f5376f200b9aa'}, 'oracle.json': {'bytes': 20021, 'sha256': '831e87aeec84388fe09a8ce0431d2dcbf9ed81a34e3940360c6a488ade38335e'}, 'expected-72.png': {'bytes': 932, 'sha256': '900566c135759dc217459cb861f188ee17b520f08112b54dbebd11984954dbd2'}, 'expected-144.png': {'bytes': 2287, 'sha256': '1b672270fbb0b4b00b65e4c3d6f9aa495ef5760c49972b173c8d24dc503f311f'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': 'e364c0abcf0b9af91d6711b06aba62c47d74ecfe2be750d7fa6dd679a23b35e8'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m['bytes'] and hashlib.sha256(b).hexdigest()==m['sha256'],n
o=json.loads((P/'oracle.json').read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f'expected-{dpi}.png').convert('RGBA');assert im.size==(528*s,192*s)
 for r in o['regions']:
  x,y,w,h=r['rect'];px=im.crop((x*s,(192-y-h)*s,(x+w)*s,(192-y)*s));assert all(c==tuple(r['rgb']+[255]) for c in px.get_flattened_data()),r['name'];visits+=w*h*s*s
assert visits==163520
print(json.dumps(dict(selected_images=2,visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
