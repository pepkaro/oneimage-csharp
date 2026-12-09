# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 1708, 'sha256': '54f6a90c4dfb780323cec5b1c5c9087a6d8030a110fecd25a2132c953803349a'}, 'oracle.json': {'bytes': 13807, 'sha256': 'ee04c8bdc263261fb55b01390346b9c139490a5cc51840d6a1427fe217735ab1'}, 'expected-72.png': {'bytes': 795, 'sha256': 'a948955b78330c8eb827ad0102db092634a5e71dc6dfe198d99e6418e86a08b3'}, 'expected-144.png': {'bytes': 1915, 'sha256': 'd04e0ee36b7e5beafe654c265cfa1105c915698338e2e4b22b01e30fbe644650'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': 'e364c0abcf0b9af91d6711b06aba62c47d74ecfe2be750d7fa6dd679a23b35e8'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m["bytes"] and hashlib.sha256(b).hexdigest()==m["sha256"],n
o=json.loads((P/"oracle.json").read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f"expected-{dpi}.png").convert("RGBA");assert im.size==(400*s,192*s)
 for r in o["regions"]:
  x,y,w,h=r["rect"];px=im.crop((x*s,(192-y-h)*s,(x+w)*s,(192-y)*s));assert all(c==tuple(r["rgb"]+[255]) for c in px.get_flattened_data()),r["name"];visits+=w*h*s*s
assert visits==125120
print(json.dumps(dict(selected_images=2,visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
