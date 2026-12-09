# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 1606, 'sha256': '6d7f1b9975498c96d4987021ad787ec0aae4ffe1b2679e4ebe17028a71ff73f1'}, 'oracle.json': {'bytes': 18583, 'sha256': 'aa04c15db28f377b37f0660e2c6618218693c582e2e02eeccacd1c4a39cff8f5'}, 'expected-72.png': {'bytes': 732, 'sha256': 'a33131f95c19349103bcdaa49d1eafe54c6e23d8d87207858db8fabfc8d1d633'}, 'expected-144.png': {'bytes': 1824, 'sha256': '13643ac2df743a97c20dd784de7df41c60908fc97262fec20203f9bf347e6b82'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': '23985fb0c398dfa9908eb4d7f501b51adf51bc0b15bc6e0b8894b9dede76494b'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m['bytes'] and hashlib.sha256(b).hexdigest()==m['sha256'],n
o=json.loads((P/'oracle.json').read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f'expected-{dpi}.png').convert('RGBA');assert im.size==(544*s,144*s)
 for r in o['regions']:
  x,y,w,h=r['rect'];px=im.crop((x*s,(144-y-h)*s,(x+w)*s,(144-y)*s));assert all(c==tuple(r['rgb']+[255]) for c in px.get_flattened_data()),r['name'];visits+=w*h*s*s
assert visits==89600
print(json.dumps(dict(selected_images=2,visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
