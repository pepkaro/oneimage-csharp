# SPDX-License-Identifier: MIT
# Prepared capture discriminator; not an executed result.
from pathlib import Path
from PIL import Image
import json,hashlib
root=Path(__file__).resolve().parent
grading=json.loads((root/"reference-grading.json").read_text());assert grading["agreement"]
oracle=json.loads((root/"oracle.json").read_text());records=[]
for row in json.loads((root/"reference-renders.json").read_text())["records"]:
 im=Image.open(root/row["output"]).convert("RGBA");s=row["dpi"]//72
 assert im.size==(384*s,104*s)
 wrong_I=0;wrong_omission=0
 for r in oracle["regions"]:
  if not r["name"].startswith("subject-"):continue
  x,y,w,h=r["rect"]
  for yy in range(y*s,(y+h)*s):
   for xx in range(x*s,(x+w)*s):
    px=(xx+.5)/s-20;py=(yy+.5)/s-40
    inside=0<=px<30 and 0<=py<30
    blue=(0,0,255,255);white=(255,255,255,255);black=(0,0,0,255)
    omitted=blue if inside else white
    is_I=any(a<=px<a+c and b<=py<b+d for a,b,c,d in [(0,24,30,6),(12,6,6,18),(0,0,30,6)])
    alternate=black if is_I else omitted
    actual=im.getpixel((xx,104*s-1-yy))
    wrong_I+=actual!=alternate;wrong_omission+=actual!=omitted
 assert wrong_I==128*s*s and wrong_omission==160*s*s
 records.append(dict(engine=row["engine"],dpi=row["dpi"],skipped_reference_wrong_glyph=wrong_I,omitted_glyph=wrong_omission))
assert len(records)==6
(root/"captured-wrong-models.json").write_text(json.dumps(dict(all_fail=True,comparisons=12,records=records,scope="Actual subject interiors compared with two frozen alternatives; no additional PDF render"),indent=2)+"\n")
print(json.dumps(dict(all_fail=True,comparisons=12)))
