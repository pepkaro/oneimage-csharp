# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 1024, 'sha256': 'efcfb9666fb059f4c7f20bd5894ac896d5f90a83d6bbc56c31ed48a5a29ccbe9'}, 'oracle.json': {'bytes': 16722, 'sha256': 'b485f62f3e8b94a7d97f88d4305ff41b51ab771bca7ccd4c999f5970dd6907f2'}, 'expected-72.png': {'bytes': 764, 'sha256': '01b80caaec49ce407dbdcaa0d4379028ee73c0473465b2030a2d80b0a9880aef'}, 'expected-144.png': {'bytes': 2034, 'sha256': '7236426a53fb593d925906653d1f6ef6ec14673084db71d80fc0d436ef31a6c4'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': 'e364c0abcf0b9af91d6711b06aba62c47d74ecfe2be750d7fa6dd679a23b35e8'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m["bytes"] and hashlib.sha256(b).hexdigest()==m["sha256"],n
o=json.loads((P/"oracle.json").read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f"expected-{dpi}.png").convert("RGBA");assert im.size==(640*s,160*s)
 for r in o["regions"]:
  x,y,w,h=r["rect"];px=im.crop((x*s,(160-y-h)*s,(x+w)*s,(160-y)*s));assert all(c==tuple(r["rgb"]+[255]) for c in px.get_flattened_data()),r["name"];visits+=w*h*s*s
assert visits==201400
print(json.dumps(dict(selected_images=2,visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
