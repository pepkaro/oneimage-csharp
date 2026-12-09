# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 4609, 'sha256': '7c0363885067fa02bd0555b7e570dc04f58df11e6c96fbeb29bbb6c1b8e048c8'}, 'oracle.json': {'bytes': 29502, 'sha256': '865e919d19ec737046fa667b04cc1d73be352968b7a5ce63c1ada74a2aeb236a'}, 'expected-72.png': {'bytes': 660, 'sha256': '81b3926fcbca1f7cfa35ab8117d1d11d27e0a67a534a06716e3fcc4d637d5ccb'}, 'expected-144.png': {'bytes': 1496, 'sha256': 'f3dab5af42472ed9758f7a4d894721e3257b396e3cbbeffb32e97e586f58c1ef'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': 'e364c0abcf0b9af91d6711b06aba62c47d74ecfe2be750d7fa6dd679a23b35e8'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m["bytes"] and hashlib.sha256(b).hexdigest()==m["sha256"],n
o=json.loads((P/"oracle.json").read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f"expected-{dpi}.png").convert("RGBA");assert im.size==(256*s,160*s)
 for r in o["regions"]:
  x,y,w,h=r["rect"];px=im.crop((x*s,(160-y-h)*s,(x+w)*s,(160-y)*s));assert all(c==tuple(r["rgb"]+[255]) for c in px.get_flattened_data()),r["name"];visits+=w*h*s*s
assert visits==53280
print(json.dumps(dict(selected_images=2,visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
