# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 1688, 'sha256': '8afd29677a76130a422b2859b25de2a1f5a9e93e24308e6cbfec8a630a2ca58c'}, 'oracle.json': {'bytes': 19807, 'sha256': 'c026a1b77f7f285031d4c4bf0e61e74ffa1d7609f755b6aaca471b5d603a7197'}, 'expected-72.png': {'bytes': 649, 'sha256': 'b280ad6cd46077911f251d864ffa0a75647c24e10703e3f1c94aa42527b27288'}, 'expected-144.png': {'bytes': 1497, 'sha256': '9c6d37753624f2da2e3d01561a21022d549d339503cda8f213cf78f6db70cfa7'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': 'e364c0abcf0b9af91d6711b06aba62c47d74ecfe2be750d7fa6dd679a23b35e8'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m['bytes'] and hashlib.sha256(b).hexdigest()==m['sha256'],n
o=json.loads((P/'oracle.json').read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f'expected-{dpi}.png').convert('RGBA');assert im.size==(256*s,192*s)
 for r in o['regions']:
  x,y,w,h=r['rect'];px=im.crop((x*s,(192-y-h)*s,(x+w)*s,(192-y)*s));assert all(c==tuple(r['rgb']+[255]) for c in px.get_flattened_data()),r['name'];visits+=w*h*s*s
assert visits==33480
print(json.dumps(dict(selected_images=2,visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
