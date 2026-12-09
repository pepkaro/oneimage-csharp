# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 1353, 'sha256': '5ca1ebea2dc37303ca1a5299c643a28ac63852c103dd496318763a91d438d1e6'}, 'oracle.json': {'bytes': 7732, 'sha256': '9cb481a601a4a50246e35645c2a582c2e1a385eb0050cea91869a0b28dc1bbbe'}, 'expected-72.png': {'bytes': 559, 'sha256': '5e07867e84ce1aa836b85a22aca9ebc8fe58d811d5d592ec5447f4cefddc67ee'}, 'expected-144.png': {'bytes': 1289, 'sha256': '5fa5e2230bdc4b15bba960ae0a40ee93e57c7a9294eee5e7e94effe9758795aa'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': 'e364c0abcf0b9af91d6711b06aba62c47d74ecfe2be750d7fa6dd679a23b35e8'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m["bytes"] and hashlib.sha256(b).hexdigest()==m["sha256"],n
o=json.loads((P/"oracle.json").read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f"expected-{dpi}.png").convert("RGBA");assert im.size==(384*s,128*s)
 for r in o["regions"]:
  x,y,w,h=r["rect"];px=im.crop((x*s,(128-y-h)*s,(x+w)*s,(128-y)*s));assert all(c==tuple(r["rgb"]+[255]) for c in px.get_flattened_data()),r["name"];visits+=w*h*s*s
assert visits==114920
print(json.dumps(dict(selected_images=2,visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
