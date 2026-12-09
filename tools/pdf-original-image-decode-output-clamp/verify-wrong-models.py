# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import json
p=Path(__file__).resolve().parent
o=json.loads((p/"oracle.json").read_text())
r=json.loads((p/"reference-renders.json").read_text())["records"]
assert len(r)==6 and {(a["engine"],a["dpi"]) for a in r}=={(e,d) for e in ["pdfium","mupdf","pdfjs"] for d in [72,144]}
result=[]
for row in r:
 im=Image.open(p/row["output"]).convert("RGBA");s=row["dpi"]//72
 assert im.size==(o["width"]*s,o["height"]*s)
 for model,expected in o["models"].items():
  wrong=0
  for reg in o["regions"]:
   rgb=reg["rgb"]
   if reg["role"]=="subject-sample":
    source=33 if reg["name"].endswith("/left") else 99
    ascending=reg["name"].startswith("ascending/")
    if model=="ignore_decode":v=source
    elif model=="clamp_decode_endpoints_before_mapping":v=source if ascending else 255-source
    elif model=="force_subject_black":v=0
    elif model=="force_subject_white":v=255
    else:raise AssertionError(model)
    rgb=[v]*3
   x,y,w,h=reg["rect"]
   wrong+=sum(pixel!=tuple(rgb+[255]) for pixel in im.crop((x*s,(o["height"]-y-h)*s,(x+w)*s,(o["height"]-y)*s)).get_flattened_data())
  assert wrong==expected["wrong"+str(row["dpi"])] and wrong>0,(row,model,wrong)
  result.append(dict(engine=row["engine"],dpi=row["dpi"],model=model,wrong=wrong))
(p/"captured-wrong-models.json").write_text(json.dumps(dict(comparisons=len(result),all_fail_as_intended=True,records=result),indent=2)+"\n")
print(json.dumps(dict(wrong_model_comparisons=len(result),all_fail_as_intended=True)))
