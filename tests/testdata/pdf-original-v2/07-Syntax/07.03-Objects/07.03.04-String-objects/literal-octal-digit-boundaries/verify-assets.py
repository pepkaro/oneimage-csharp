# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).resolve().parent
EXPECTED={'original.pdf': {'bytes': 2810, 'sha256': '7a7a38d992f2c6c066ef7ffc77ce4e194441a0533f45b37d2753fc7b4bf56897'}, 'oracle.json': {'bytes': 27633, 'sha256': 'a4a96b4acd51f0437d60afab66b83be30b7609502ec72eea23e9d36eb7fb092e'}, 'expected-72.png': {'bytes': 703, 'sha256': '409f1b0a0bad9d4f5f7e7781712c2d0dc555c0b504ba54b1d9d0f6da39ec558f'}, 'expected-144.png': {'bytes': 1791, 'sha256': 'c507c52ef4c6d6851b9fb974919eef943ed1ad4aa0cfc831bd2e86b0ac08a106'}, 'LICENSE-MIT.txt': {'bytes': 1089, 'sha256': 'e364c0abcf0b9af91d6711b06aba62c47d74ecfe2be750d7fa6dd679a23b35e8'}}
for n,m in EXPECTED.items():
 b=(P/n).read_bytes();assert len(b)==m['bytes'] and hashlib.sha256(b).hexdigest()==m['sha256'],n
o=json.loads((P/'oracle.json').read_text());visits=0
for dpi in [72,144]:
 s=dpi//72;im=Image.open(P/f'expected-{dpi}.png').convert('RGBA');assert im.size==(640*s,128*s)
 for r in o['regions']:
  x,y,w,h=r['rect'];px=im.crop((x*s,(128-y-h)*s,(x+w)*s,(128-y)*s));assert all(c==tuple(r['rgb']+[255]) for c in px.get_flattened_data()),r['name'];visits+=w*h*s*s
assert visits==75840
print(json.dumps(dict(selected_images=2,visits=visits,wrong=0,fixture_and_oracle_hashes_verified=True)))
