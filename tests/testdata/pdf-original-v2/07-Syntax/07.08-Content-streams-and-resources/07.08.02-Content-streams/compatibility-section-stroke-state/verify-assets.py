# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 730, 'sha256': 'fd9480a0c805e4d16684a6b868047fe468cd5d0a48db71234b4e6502d8733e96'}, 'oracle.json': {'bytes': 8217, 'sha256': '6e85fe05392ad03d14be7c07407d5269b948447231fd4c230865f7b9991b678e'}, 'expected-72.png': {'bytes': 669, 'sha256': '84757cb0975a2eaec8a18656d370a44cea1e659fdb492b637bb128bc2fe9b459'}, 'expected-144.png': {'bytes': 1634, 'sha256': 'cf15ef8d9359e9fe8fce1e3079067cac93fa16d680db1f5acc8d0532736bc4ea'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': '23985fb0c398dfa9908eb4d7f501b51adf51bc0b15bc6e0b8894b9dede76494b'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m['bytes'] and hashlib.sha256(b).hexdigest()==m['sha256'],n
o=json.loads((P/'oracle.json').read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f'expected-{dpi}.png').convert('RGBA');assert im.size==(416*s,160*s)
 for r in o['regions']:
  x,y,w,h=r['rect'];px=im.crop((x*s,(160-y-h)*s,(x+w)*s,(160-y)*s));assert all(c==tuple(r['rgb']+[255]) for c in px.get_flattened_data()),r['name'];visits+=w*h*s*s
assert visits==62160
print(json.dumps(dict(selected_images=2,visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
