# SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib,json
from PIL import Image
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 2265, 'sha256': '1b023e42039daa23215682e0efd36cf99823e65b0dee0031b125b8f24abaf657'}, 'oracle.json': {'bytes': 17133, 'sha256': '72a68f418c235b4af6170c664984e3f1c99a3f630f2f953ba404417d37e2ae5b'}, 'expected-72.png': {'bytes': 771, 'sha256': 'ffe380599d1aa07818902bde57b6fcad1f780927404c8ec30c1b3f12d43e3f28'}, 'expected-144.png': {'bytes': 1627, 'sha256': 'fa34b92c89cd6a5a53da93efc14d075816f4dfa1bb55d52fe285f08accb8bb20'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': 'e364c0abcf0b9af91d6711b06aba62c47d74ecfe2be750d7fa6dd679a23b35e8'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m["bytes"] and hashlib.sha256(b).hexdigest()==m["sha256"],n
o=json.loads((P/"oracle.json").read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f"expected-{dpi}.png").convert("RGBA");assert im.size==(400*s,144*s)
 for r in o["regions"]:
  x,y,w,h=r["rect"];pixels=im.crop((x*s,(144-y-h)*s,(x+w)*s,(144-y)*s))
  assert all(v==tuple(r["rgb"]+[255]) for v in pixels.get_flattened_data()),r["name"]
  visits+=w*h*s*s
assert visits==79440
print(json.dumps(dict(selected_images=2,guarded_visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
