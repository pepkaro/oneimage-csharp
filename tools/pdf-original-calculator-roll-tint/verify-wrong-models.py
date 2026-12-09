# SPDX-License-Identifier: MIT
# Prepared discriminator; no execution or reference result embedded.
from pathlib import Path
from PIL import Image
import json
root=Path(__file__).resolve().parent
assert json.loads((root/"reference-grading.json").read_text())["agreement"]
oracle=json.loads((root/"oracle.json").read_text());result=[]
rows=json.loads((root/"reference-renders.json").read_text())["records"]
assert len(rows)==6
for row in rows:
 s=row["dpi"]//72;im=Image.open(root/row["output"]).convert("RGBA");assert im.size==(384*s,256*s)
 for model in ["ignore-final-roll","reverse-roll-sign"]:
  wrong=0;visits=0
  for r in oracle["regions"]:
   parts=r["name"].split("/")
   if len(parts)!=3 or parts[1]!="subject" or parts[2] not in ["core","lower-corner","upper-corner"]:continue
   if parts[0].endswith("-zero"):rgb=(255,255,255)
   elif model=="ignore-final-roll":rgb=(255,0,0)
   else:rgb=(0,0,255) if parts[0].startswith("positive-") else (0,255,0)
   x,y,w,h=r["rect"];data=tuple(im.crop((x*s,(256-y-h)*s,(x+w)*s,(256-y)*s)).get_flattened_data())
   wrong+=sum(v!=rgb+(255,) for v in data);visits+=len(data)
  assert wrong==1920*s*s
  result.append(dict(engine=row["engine"],dpi=row["dpi"],model=model,visits=visits,wrong=wrong))
(root/"captured-wrong-models.json").write_text(json.dumps(dict(all_fail=True,comparisons=12,records=result,scope="Two frozen alternative RGB outputs compared with actual subject interiors; no additional renders"),indent=2)+"\n")
print(json.dumps(dict(all_fail=True,comparisons=12)))
