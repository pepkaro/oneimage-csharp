# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import json,hashlib
r=Path(__file__).resolve().parent;p=json.loads((r/"provenance.json").read_text());o=json.loads((r/"oracle.json").read_text())
assert hashlib.sha256((r/"original.pdf").read_bytes()).hexdigest()==p["input_sha256"]
assert hashlib.sha256((r/"oracle.json").read_bytes()).hexdigest()==p["oracle_sha256"]
for dpi in [72,144]:
 m=p["expected_images"][str(dpi)];f=r/m["file"];assert hashlib.sha256(f.read_bytes()).hexdigest()==m["sha256"]
 s=dpi//72;im=Image.open(f).convert("RGBA");assert im.size==(384*s,104*s)
 for g in o["regions"]:
  x,y,w,h=g["rect"];pixels=im.crop((x*s,(104-y-h)*s,(x+w)*s,(104-y)*s))
  assert all(v==tuple(g["rgb"]+[255]) for v in pixels.get_flattened_data()),g["name"]
print("Exact original, oracle and both selected expected images verified")
