# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 1739, 'sha256': '1748e816fb116052ea544a13566347928c7f43bc72c6bd78c220ae7a625ca019'}, 'oracle.json': {'bytes': 14535, 'sha256': '8fbcb13fec104e80c0ea6f3329326d0ee486cd68aa5adaea7f5115ff7e097dc7'}, 'expected-72.png': {'bytes': 828, 'sha256': '1cd5f3598e18eb7ce89eac30bf397a2f5b00a62d2dbc530fc4971ed64d439314'}, 'expected-144.png': {'bytes': 2100, 'sha256': '90afbe307f7e3c14edb70a60b1a2f9ab501d8c9e4be45c0fee1763b49aca65b5'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': '23985fb0c398dfa9908eb4d7f501b51adf51bc0b15bc6e0b8894b9dede76494b'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m['bytes'] and hashlib.sha256(b).hexdigest()==m['sha256'],n
o=json.loads((P/'oracle.json').read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f'expected-{dpi}.png').convert('RGBA');assert im.size==(640*s,160*s)
 for r in o['regions']:
  x,y,w,h=r['rect'];px=im.crop((x*s,(160-y-h)*s,(x+w)*s,(160-y)*s));assert all(c==tuple(r['rgb']+[255]) for c in px.get_flattened_data()),r['name'];visits+=w*h*s*s
assert visits==199840
print(json.dumps(dict(selected_images=2,visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
