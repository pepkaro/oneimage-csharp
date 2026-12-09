# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 1564, 'sha256': 'b8ba3dace8ecc7fc608ddecb83531f42b55e64e3eb8fe1d500df60577011f4a5'}, 'oracle.json': {'bytes': 9694, 'sha256': '7ab1b7368748930c899cfe34b6076198a85afa58c0fd0a73c8f40f2dab8298ba'}, 'expected-72.png': {'bytes': 670, 'sha256': 'd17c5f5beb14518494e30adbf56beebe441fe8d50707f94ab4e283445938d166'}, 'expected-144.png': {'bytes': 1618, 'sha256': 'e64cbb212ca65669d038a949d8a1014ec6cc5cd7838ce88365cd7f8b19ba9334'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': 'e364c0abcf0b9af91d6711b06aba62c47d74ecfe2be750d7fa6dd679a23b35e8'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m['bytes'] and hashlib.sha256(b).hexdigest()==m['sha256'],n
o=json.loads((P/'oracle.json').read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f'expected-{dpi}.png').convert('RGBA');assert im.size==(400*s,160*s)
 for r in o['regions']:
  x,y,w,h=r['rect'];px=im.crop((x*s,(160-y-h)*s,(x+w)*s,(160-y)*s));assert all(c==tuple(r['rgb']+[255]) for c in px.get_flattened_data()),r['name'];visits+=w*h*s*s
assert visits==62560
print(json.dumps(dict(selected_images=2,visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
