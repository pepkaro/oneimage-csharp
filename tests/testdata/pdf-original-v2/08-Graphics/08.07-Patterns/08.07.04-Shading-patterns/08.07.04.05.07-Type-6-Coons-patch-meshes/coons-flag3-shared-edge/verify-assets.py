# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 1260, 'sha256': 'b2f7a3c9d93fb524805e209685803db59f118743845e6f19c104b5c9315ea31c'}, 'oracle.json': {'bytes': 3972, 'sha256': '2b25fe7e88597c5243ea55b2ef1d6fa833da15122bb493359d2ecc91f7be5a47'}, 'expected-72.png': {'bytes': 645, 'sha256': '8a04d131e117ff78587a502c91bfd78c770b6369a07a388c01d52356ceeba2dd'}, 'expected-144.png': {'bytes': 1612, 'sha256': 'c2c4713efd3ad90efc982644557b4a3ae531567f15e64c808ab67c7968c99d7d'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': '23985fb0c398dfa9908eb4d7f501b51adf51bc0b15bc6e0b8894b9dede76494b'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m['bytes'] and hashlib.sha256(b).hexdigest()==m['sha256'],n
o=json.loads((P/'oracle.json').read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f'expected-{dpi}.png').convert('RGBA');assert im.size==(416*s,160*s)
 for r in o['regions']:
  x,y,w,h=r['rect'];px=im.crop((x*s,(160-y-h)*s,(x+w)*s,(160-y)*s));assert all(c==tuple(r['rgb']+[255]) for c in px.get_flattened_data()),r['name'];visits+=w*h*s*s
assert visits==122240
print(json.dumps(dict(selected_images=2,visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
