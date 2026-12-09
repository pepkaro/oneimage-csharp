# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 1598, 'sha256': 'c7df084b3bb91698700b72e041a970693d9e77c93217018e5ceb9617098ae11e'}, 'oracle.json': {'bytes': 12263, 'sha256': '0b7d44624e3a18b3d3e68e0f7db9fbf60b96c849ac47e8a1c409d5918da63171'}, 'expected-72.png': {'bytes': 709, 'sha256': '1cfd6e79fb60893a38de633c1cb2d0eb8a743f5fa1273965607b3b685b61992a'}, 'expected-144.png': {'bytes': 1847, 'sha256': 'b2cecd7dd06b0889c556033ffd6ebfa7b0351604f8264f2208bcaeada4146a0e'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': 'e364c0abcf0b9af91d6711b06aba62c47d74ecfe2be750d7fa6dd679a23b35e8'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m['bytes'] and hashlib.sha256(b).hexdigest()==m['sha256'],n
o=json.loads((P/'oracle.json').read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f'expected-{dpi}.png').convert('RGBA');assert im.size==(624*s,144*s)
 for r in o['regions']:
  x,y,w,h=r['rect'];px=im.crop((x*s,(144-y-h)*s,(x+w)*s,(144-y)*s));assert all(c==tuple(r['rgb']+[255]) for c in px.get_flattened_data()),r['name'];visits+=w*h*s*s
assert visits==114360
print(json.dumps(dict(selected_images=2,visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
