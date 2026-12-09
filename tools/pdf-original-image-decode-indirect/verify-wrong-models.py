# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import json
root=Path(__file__).resolve().parent
assert json.loads((root/"reference-grading.json").read_text())["agreement"]
oracle=json.loads((root/"oracle.json").read_text());rows=json.loads((root/"reference-renders.json").read_text())["records"];assert len(rows)==6
models={"ignore_all_decode":({"direct","whole-array","element-array"},4608),"ignore_whole_array":({"whole-array"},1536),"ignore_element_references":({"element-array"},1536)};result=[]
for row in rows:
 s=row["dpi"]//72;im=Image.open(root/row["output"]).convert("RGBA");assert im.size==(336*s,128*s)
 for model,(panels,expected) in models.items():
  visits=wrong=0
  for r in oracle["regions"]:
   if r["panel"] not in panels or r["role"] not in {"decode-left","decode-right"}:continue
   rgb=(0,0,0) if r["role"]=="decode-left" else (255,255,255)
   x,y,w,h=r["rect"];a=im.crop((x*s,(128-y-h)*s,(x+w)*s,(128-y)*s))
   data=tuple(a.get_flattened_data());visits+=len(data);wrong+=sum(v!=rgb+(255,) for v in data)
  assert wrong==expected*s*s
  result.append(dict(engine=row["engine"],dpi=row["dpi"],model=model,visits=visits,wrong=wrong))
(root/"captured-wrong-models.json").write_text(json.dumps({"all_fail":True,"comparisons":18,"records":result,"scope":"Frozen omitted-Decode paint models on actual captures; no extra PDF inputs or renders"},indent=2)+"\n")
print(json.dumps({"all_fail":True,"comparisons":18}))
