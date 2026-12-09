# SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib,json
from PIL import Image
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 978, 'sha256': '909e8c20d77f810dc012ca111e15e36560c8f469dedcaefef32315f39c472c62'}, 'oracle.json': {'bytes': 11245, 'sha256': '1ff5f3551592958382637dc6d70464e189620a6d204cae0bbba792f939814026'}, 'expected-72.png': {'bytes': 594, 'sha256': 'bf34ec1c394ac35069fcb4582a4ef5371ad8d5eddb71fcdd2635a35a2863664a'}, 'expected-144.png': {'bytes': 1303, 'sha256': 'd29fbf26f4c96db2b57c72808e90a51818b7ff823103d2980b698dcfddb9670f'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': 'e364c0abcf0b9af91d6711b06aba62c47d74ecfe2be750d7fa6dd679a23b35e8'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m['bytes'] and hashlib.sha256(b).hexdigest()==m['sha256'],n
o=json.loads((P/'oracle.json').read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f'expected-{dpi}.png').convert('RGBA');assert im.size==(416*s,112*s)
 for r in o['regions']:
  x,y,w,h=r['rect'];px=im.crop((x*s,(112-y-h)*s,(x+w)*s,(112-y)*s));assert all(c==tuple(r['rgb']+[255]) for c in px.get_flattened_data()),r['name'];visits+=w*h*s*s
assert visits==12080
print(json.dumps({'selected_images':2,'guarded_visits':visits,'wrong':0,'fixture_and_oracle_hashes_verified':True}))
