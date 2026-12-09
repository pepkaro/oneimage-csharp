# SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib,json
from PIL import Image
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 3087, 'sha256': 'bdc961aad248293ec6e9d25539c6c37bfaf2c5766ad42699d6dc5dd6fde7d1a6'}, 'oracle.json': {'bytes': 27158, 'sha256': '6412348fc21fab054ef7e126b75da4de859f6a553d713964a242c7960cebdc34'}, 'expected-72.png': {'bytes': 1028, 'sha256': 'daaf06de91731bc40c0c1f39be788a680b0bdeca3fb3d74c3a5a2df6a837f543'}, 'expected-144.png': {'bytes': 2260, 'sha256': '0994d174e8ed8e39f43426022985c2a9cd1b3d490a0da62ab97f93a16e69da1a'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': 'e364c0abcf0b9af91d6711b06aba62c47d74ecfe2be750d7fa6dd679a23b35e8'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m["bytes"] and hashlib.sha256(b).hexdigest()==m["sha256"],n
o=json.loads((P/"oracle.json").read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f"expected-{dpi}.png").convert("RGBA");assert im.size==(384*s,208*s)
 for r in o["regions"]:
  x,y,w,h=r["rect"];pixels=im.crop((x*s,(208-y-h)*s,(x+w)*s,(208-y)*s))
  assert all(v==tuple(r["rgb"]+[255]) for v in pixels.get_flattened_data()),r["name"]
  visits+=w*h*s*s
assert visits==159840
print(json.dumps(dict(selected_images=2,guarded_visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
