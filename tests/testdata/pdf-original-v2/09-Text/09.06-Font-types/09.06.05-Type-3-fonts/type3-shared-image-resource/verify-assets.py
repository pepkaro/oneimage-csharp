# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import json,hashlib
r=Path(__file__).resolve().parent
p=json.loads((r/"provenance.json").read_text())
assert hashlib.sha256((r/"original.pdf").read_bytes()).hexdigest()==p["input_sha256"]
assert hashlib.sha256((r/"oracle.json").read_bytes()).hexdigest()==p["oracle_sha256"]
o=json.loads((r/"oracle.json").read_text())
for dpi in [72,144]:
 s=dpi//72
 for page in [0,1]:
  im=Image.open(r/("expected-"+str(dpi)+"-p"+str(page)+".png")).convert("RGBA")
  assert im.size==(292*s,120*s)
  for g in o["pages"][page]["regions"]:
   x,y,w,h=g["rect"];pixels=im.crop((x*s,(120-y-h)*s,(x+w)*s,(120-y)*s))
   assert all(v==tuple(g["rgb"]+[255]) for v in pixels.get_flattened_data()),g["name"]
print("Original, oracle and four selected expected images verified")
