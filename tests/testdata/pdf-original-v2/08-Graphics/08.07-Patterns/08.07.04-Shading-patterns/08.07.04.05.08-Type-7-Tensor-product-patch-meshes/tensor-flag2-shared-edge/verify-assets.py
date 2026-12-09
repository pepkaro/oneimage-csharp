# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 1327, 'sha256': '5a6a69677104119fc9d40ec1dac3638614460496b85d396335c9b8db92a14807'}, 'oracle.json': {'bytes': 3987, 'sha256': 'c76e357f0ce1ec87021585476763a7ed0dee12d54b854140ceb90479b3687e74'}, 'expected-72.png': {'bytes': 640, 'sha256': '538c45de75724e7320547793e672d366185ad15709cd768ba62c99fb28a16adc'}, 'expected-144.png': {'bytes': 1503, 'sha256': '823a560036eddb9fa189afdde049aac7dbcdf3d18c440a51b8d9f12912cb1b6e'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': '23985fb0c398dfa9908eb4d7f501b51adf51bc0b15bc6e0b8894b9dede76494b'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m['bytes'] and hashlib.sha256(b).hexdigest()==m['sha256'],n
o=json.loads((P/'oracle.json').read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f'expected-{dpi}.png').convert('RGBA');assert im.size==(560*s,136*s)
 for r in o['regions']:
  x,y,w,h=r['rect'];px=im.crop((x*s,(136-y-h)*s,(x+w)*s,(136-y)*s));assert all(c==tuple(r['rgb']+[255]) for c in px.get_flattened_data()),r['name'];visits+=w*h*s*s
assert visits==156800
print(json.dumps(dict(selected_images=2,visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
