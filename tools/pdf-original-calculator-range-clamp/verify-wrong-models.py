# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import json
root=Path(__file__).resolve().parent
assert json.loads((root/"reference-grading.json").read_text())["agreement"]
oracle=json.loads((root/"oracle.json").read_text());rows=json.loads((root/"reference-renders.json").read_text())["records"];assert len(rows)==6
result=[]
for row in rows:
 s=row["dpi"]//72;im=Image.open(root/row["output"]).convert("RGBA");assert im.size==(368*s,176*s)
 for model in ["ignore_output_range","force_all_type4_black","force_all_type4_white"]:
  visits=wrong=0
  for r in oracle["regions"]:
   if r["role"]!="paint" or r["panel"] not in {"subject","broad-control"}:continue
   if model=="ignore_output_range":
    v=(255 if r["row"]=="upper" else 0) if r["panel"]=="subject" else r["rgb"][0]
   else:v=0 if model=="force_all_type4_black" else 255
   x,y,w,h=r["rect"];a=tuple(im.crop((x*s,(176-y-h)*s,(x+w)*s,(176-y)*s)).get_flattened_data())
   visits+=len(a);wrong+=sum(c!=(v,v,v,255) for c in a)
  assert wrong==1920*s*s
  result.append(dict(engine=row["engine"],dpi=row["dpi"],model=model,visits=visits,wrong=wrong))
(root/"captured-wrong-models.json").write_text(json.dumps({"all_fail":True,"comparisons":18,"records":result,"scope":"Three frozen alternative output models compared with actual Type4 interiors; no additional renders"},indent=2)+"\n")
print(json.dumps({"all_fail":True,"comparisons":18}))
