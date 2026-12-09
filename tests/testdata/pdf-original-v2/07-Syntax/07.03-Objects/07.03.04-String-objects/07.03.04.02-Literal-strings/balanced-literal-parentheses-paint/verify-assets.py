# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 1906, 'sha256': 'de52da5f05a389dec964e9c07f15465ab4b2c6c6e13ac1e2bfc3d1f0bcfc42ec'}, 'oracle.json': {'bytes': 13033, 'sha256': 'e2861635a7aeecd8e96dfc441738f551b44519fd03e55435b364852f2e2a4df9'}, 'expected-72.png': {'bytes': 857, 'sha256': '60e7a8a3c5e7b02bb1ea3fed7ac6b173541357c848632fbcc8fb0f487a87e019'}, 'expected-144.png': {'bytes': 2190, 'sha256': 'e031b7310d092634fd4d97af32953da3450e2811b27200ad1d9e4e9c264c4210'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': 'e364c0abcf0b9af91d6711b06aba62c47d74ecfe2be750d7fa6dd679a23b35e8'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m["bytes"] and hashlib.sha256(b).hexdigest()==m["sha256"],n
o=json.loads((P/"oracle.json").read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f"expected-{dpi}.png").convert("RGBA");assert im.size==(512*s,192*s)
 for r in o["regions"]:
  x,y,w,h=r["rect"];px=im.crop((x*s,(192-y-h)*s,(x+w)*s,(192-y)*s));assert all(c==tuple(r["rgb"]+[255]) for c in px.get_flattened_data()),r["name"];visits+=w*h*s*s
assert visits==279840
print(json.dumps(dict(selected_images=2,visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
