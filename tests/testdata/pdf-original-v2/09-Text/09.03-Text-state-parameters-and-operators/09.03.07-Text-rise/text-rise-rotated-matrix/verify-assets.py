# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 1237, 'sha256': '184d9a3d427ecc32529c90ba91a9454e53a191972c9807e83f54d34a11deea49'}, 'oracle.json': {'bytes': 11734, 'sha256': '59b3008b61b892091b27ef58b86ae24ed496eff63a6f108bc3c420aa121dbfc8'}, 'expected-72.png': {'bytes': 622, 'sha256': '4afb9f2b4ed7436476775f0bbca98071647201ea62658d964583c98b7246284b'}, 'expected-144.png': {'bytes': 1495, 'sha256': 'fd63450b135d1da80128c5b7f5c95cff96c2fdacd473c49669c74dd78c9d6059'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': '23985fb0c398dfa9908eb4d7f501b51adf51bc0b15bc6e0b8894b9dede76494b'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m['bytes'] and hashlib.sha256(b).hexdigest()==m['sha256'],n
o=json.loads((P/'oracle.json').read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f'expected-{dpi}.png').convert('RGBA');assert im.size==(512*s,128*s)
 for r in o['regions']:
  x,y,w,h=r['rect'];px=im.crop((x*s,(128-y-h)*s,(x+w)*s,(128-y)*s));assert all(c==tuple(r['rgb']+[255]) for c in px.get_flattened_data()),r['name'];visits+=w*h*s*s
assert visits==64800
print(json.dumps(dict(selected_images=2,visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
