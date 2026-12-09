# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 801, 'sha256': '5f85dd2d68e6943cf757743b01f8c21a4c44761318c47640b0c1069d0689c2bf'}, 'oracle.json': {'bytes': 13518, 'sha256': '33a9cf865957a29693c846e29ab11c53bf2e60dcbab2e80e6aa98bd42f611e1c'}, 'expected-72.png': {'bytes': 803, 'sha256': '5bfa0da1cf1bb01e580257e5b117490565b915f5ee1a16c710d39d37787df1e3'}, 'expected-144.png': {'bytes': 2067, 'sha256': '41eba74626a7526e3521c01973086e4786846046084bdef1d4848537d26890df'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': 'e364c0abcf0b9af91d6711b06aba62c47d74ecfe2be750d7fa6dd679a23b35e8'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m["bytes"] and hashlib.sha256(b).hexdigest()==m["sha256"],n
o=json.loads((P/"oracle.json").read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f"expected-{dpi}.png").convert("RGBA");assert im.size==(640*s,160*s)
 for r in o["regions"]:
  x,y,w,h=r["rect"];px=im.crop((x*s,(160-y-h)*s,(x+w)*s,(160-y)*s));assert all(c==tuple(r["rgb"]+[255]) for c in px.get_flattened_data()),r["name"];visits+=w*h*s*s
assert visits==249440
print(json.dumps(dict(selected_images=2,visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
