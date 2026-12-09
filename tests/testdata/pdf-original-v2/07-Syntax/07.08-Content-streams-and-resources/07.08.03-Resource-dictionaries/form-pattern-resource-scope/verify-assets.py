# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 2912, 'sha256': '5eb513ebeb7ccc81218168d4138f9d32ebdeb1d33ada85c83df9b8c47d71d0ab'}, 'oracle.json': {'bytes': 17632, 'sha256': 'e195273154158c6c8ca35d6402e9596d067a69022ea22810491bd9325b14ef6e'}, 'expected-72.png': {'bytes': 794, 'sha256': 'd93020f08f5c81fdc897eb51e1839cddccb9ff63ac22249400436ffe5e7cac8b'}, 'expected-144.png': {'bytes': 1928, 'sha256': '37d46b5d72e13a40c4ac66adb9c3689a6e9c965d57874579d25b5aaa1f1760cf'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': 'e364c0abcf0b9af91d6711b06aba62c47d74ecfe2be750d7fa6dd679a23b35e8'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m["bytes"] and hashlib.sha256(b).hexdigest()==m["sha256"],n
o=json.loads((P/"oracle.json").read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f"expected-{dpi}.png").convert("RGBA");assert im.size==(656*s,128*s)
 for r in o["regions"]:
  x,y,w,h=r["rect"];px=im.crop((x*s,(128-y-h)*s,(x+w)*s,(128-y)*s));assert all(c==tuple(r["rgb"]+[255]) for c in px.get_flattened_data()),r["name"];visits+=w*h*s*s
assert visits==144320
print(json.dumps(dict(selected_images=2,visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
