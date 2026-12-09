# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 1322, 'sha256': 'b3a2c3cf2f67cce4e4e5400220a349aeaa2c776a5a8f01cfbafea95c427fc2d5'}, 'oracle.json': {'bytes': 13168, 'sha256': '3e5f35e9ba8457780358962e0a2bc9abd0dc99348a674cd02039807d0497604a'}, 'expected-72.png': {'bytes': 668, 'sha256': '4c8b05ec5d3ea398187e284208253c3a93ac01de42b2146a5b6c76485a7f4cca'}, 'expected-144.png': {'bytes': 1635, 'sha256': '6021d7779def902113b14c657c341ff207e9332e29a2ff44ad8860fbee11bb6f'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': 'e364c0abcf0b9af91d6711b06aba62c47d74ecfe2be750d7fa6dd679a23b35e8'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m['bytes'] and hashlib.sha256(b).hexdigest()==m['sha256'],n
o=json.loads((P/'oracle.json').read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f'expected-{dpi}.png').convert('RGBA');assert im.size==(416*s,160*s)
 for r in o['regions']:
  x,y,w,h=r['rect'];px=im.crop((x*s,(160-y-h)*s,(x+w)*s,(160-y)*s));assert all(c==tuple(r['rgb']+[255]) for c in px.get_flattened_data()),r['name'];visits+=w*h*s*s
assert visits==53520
print(json.dumps(dict(selected_images=2,visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
