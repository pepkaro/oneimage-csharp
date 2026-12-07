# SPDX-License-Identifier: MIT
"""Verify existing captures only; Python 3 + Pillow. No PDF renderer invoked."""
from pathlib import Path
import json,hashlib
from PIL import Image
p=Path(__file__).resolve().parent
for item in json.loads((p/'SHA256SUMS.json').read_text())['files']:
 f=p/item['path'];assert len(f.read_bytes())==item['bytes'] and hashlib.sha256(f.read_bytes()).hexdigest()==item['sha256'],item['path']
o=json.loads((p/'oracle.json').read_text());rows=json.loads((p/'evidence/reference-captures.json').read_text())['records'];assert len(rows)==6
for r in rows:
 f=p/'evidence'/r['output'];assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256'];im=Image.open(f).convert('RGBA');s=r['dpi']//72;assert im.size==(320*s,128*s);wrong=visits=0
 for name,l,b,w,h,g in o['regions']:
  for pixel in im.crop((l*s,(128-b-h)*s,(l+w)*s,(128-b)*s)).get_flattened_data():
   visits+=1;wrong+=pixel!=(g,g,g,255)
 assert wrong==0 and visits==o['visits72']*s*s
 print(r['engine'],r['dpi'],visits,wrong)
print('Six recovered reference images verified; zero rendering calls.')
