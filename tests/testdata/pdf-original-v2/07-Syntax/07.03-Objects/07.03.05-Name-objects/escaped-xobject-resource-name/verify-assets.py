# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 1163, 'sha256': 'bb7af92611a123c5083d57c6f0475bf8ba5574958e512c51ec9e9592c6c51e79'}, 'oracle.json': {'bytes': 8067, 'sha256': '99b4f4045190ba2984799cdec1ee225885f2ede6fadf7a0312b1240960a2e2c0'}, 'expected-72.png': {'bytes': 613, 'sha256': 'daf45dd124277cf0dc1603a06fa4933423fa97639b3bdb112b5f52598904e606'}, 'expected-144.png': {'bytes': 1511, 'sha256': '35e217fa2d1d1f783cd635e71f4654cf4c4eb4ae3dfc2259dc3bf076fc0fcf82'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': 'e364c0abcf0b9af91d6711b06aba62c47d74ecfe2be750d7fa6dd679a23b35e8'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m["bytes"] and hashlib.sha256(b).hexdigest()==m["sha256"],n
o=json.loads((P/"oracle.json").read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f"expected-{dpi}.png").convert("RGBA");assert im.size==(496*s,128*s)
 for r in o["regions"]:
  x,y,w,h=r["rect"];px=im.crop((x*s,(128-y-h)*s,(x+w)*s,(128-y)*s));assert all(c==tuple(r["rgb"]+[255]) for c in px.get_flattened_data()),r["name"];visits+=w*h*s*s
assert visits==198880
print(json.dumps(dict(selected_images=2,visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
