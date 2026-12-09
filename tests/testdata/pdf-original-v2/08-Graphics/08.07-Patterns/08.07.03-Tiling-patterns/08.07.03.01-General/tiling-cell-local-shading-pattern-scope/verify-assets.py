# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 2356, 'sha256': 'e23c27c6837205705f2ff33db05e803d6e5b17d35a98127b7416ba26c445f7a8'}, 'oracle.json': {'bytes': 4381, 'sha256': '676107a02412115f6618dc280c0d49a9430fc823ff2c5e20149fa99775a8ed94'}, 'expected-72.png': {'bytes': 656, 'sha256': '4f92866ac59d5e79cd02e56e62f71a6c9b204453e585746d63dd122d4c374c6e'}, 'expected-144.png': {'bytes': 1696, 'sha256': 'c851baa3c65c51f0c2fe2ed080eb11ba61ebe3f16a4d8902fa01651103864b71'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': 'e364c0abcf0b9af91d6711b06aba62c47d74ecfe2be750d7fa6dd679a23b35e8'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m["bytes"] and hashlib.sha256(b).hexdigest()==m["sha256"],n
o=json.loads((P/"oracle.json").read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f"expected-{dpi}.png").convert("RGBA");assert im.size==(656*s,128*s)
 for r in o["regions"]:
  x,y,w,h=r["rect"];px=im.crop((x*s,(128-y-h)*s,(x+w)*s,(128-y)*s));assert all(c==tuple(r["rgb"]+[255]) for c in px.get_flattened_data()),r["name"];visits+=w*h*s*s
assert visits==219200
print(json.dumps(dict(selected_images=2,visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
