# SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib,json
from PIL import Image
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 2159, 'sha256': 'c36717dbceaae3aaae1ef7064ed833234c5175152dfcaa36584203fc4f537301'}, 'oracle.json': {'bytes': 21075, 'sha256': '8a90d73ad53a134e774ac604b413434e0fba5ee3b9a2c50ab9b7861cc7327363'}, 'expected-72.png': {'bytes': 733, 'sha256': '1ed7a981bf1fa126de80e2898d2c875c86a436f2de30a85093d54128e58ee5a8'}, 'expected-144.png': {'bytes': 1585, 'sha256': '17441985fa987992811345126dae254fbae936eb0e2db030f8edf1172d4d7f38'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': 'e364c0abcf0b9af91d6711b06aba62c47d74ecfe2be750d7fa6dd679a23b35e8'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m["bytes"] and hashlib.sha256(b).hexdigest()==m["sha256"],n
o=json.loads((P/"oracle.json").read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f"expected-{dpi}.png").convert("RGBA");assert im.size==(400*s,144*s)
 for r in o["regions"]:
  x,y,w,h=r["rect"];pixels=im.crop((x*s,(144-y-h)*s,(x+w)*s,(144-y)*s))
  assert all(v==tuple(r["rgb"]+[255]) for v in pixels.get_flattened_data()),r["name"]
  visits+=w*h*s*s
assert visits==83760
print(json.dumps(dict(selected_images=2,guarded_visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
