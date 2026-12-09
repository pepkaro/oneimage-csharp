# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 1137, 'sha256': 'c428052668f2114ee5fc3d3311fd1a784e947a66ebb696a3ecb75e1a0b3696c8'}, 'oracle.json': {'bytes': 25359, 'sha256': '242509f9ad2953b598cc0e356f610e749f68fa2de95ab4cf52bb5db0511db872'}, 'expected-72.png': {'bytes': 570, 'sha256': '622a2bfa34883288681d66da916d08c2a23a1d0bb3b30c3be0eebecb75312538'}, 'expected-144.png': {'bytes': 1378, 'sha256': 'fb87a37c2f6eb9e2c0a82eabc811cea8ba12f1b097763cb69fe24b7dccda15db'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': 'e364c0abcf0b9af91d6711b06aba62c47d74ecfe2be750d7fa6dd679a23b35e8'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m['bytes'] and hashlib.sha256(b).hexdigest()==m['sha256'],n
o=json.loads((P/'oracle.json').read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f'expected-{dpi}.png').convert('RGBA');assert im.size==(448*s,128*s)
 for r in o['regions']:
  x,y,w,h=r['rect'];px=im.crop((x*s,(128-y-h)*s,(x+w)*s,(128-y)*s));assert all(c==tuple(r['rgb']+[255]) for c in px.get_flattened_data()),r['name'];visits+=w*h*s*s
assert visits==72600
print(json.dumps(dict(selected_images=2,visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
