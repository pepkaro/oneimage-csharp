# SPDX-License-Identifier: MIT
"""Verify selected PR95 assets. No PDF renderer or product assembly is invoked."""
from pathlib import Path
from PIL import Image
import hashlib,json
root=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads((root/"pr95-manifest.json").read_text());assert len(m["cases"])==8
checked=images=0
for case in m["cases"]:
 d=root/case["directory"];p=json.loads((d/case["provenance"]).read_text())
 assert sha(d/"fixture.pdf")==p["pdf"]["sha256"]==case["pdfSha256"]
 for row in p["selectedExpectedImages"]:
  f=d/row["file"];assert sha(f)==row["sha256"]
  s=row["dpi"]//72;h=p["settings"]["heightPoints"];w=p["settings"]["widthPoints"];count=0
  with Image.open(f) as im:
   assert im.size==(w*s,h*s);rgb=im.convert("RGB");px=rgb.load()
   for r in p["oracle"]["regions"]:
    x,y,rw,rh=r["rect"]
    for yy in range((h-y-rh)*s,(h-y)*s):
     for xx in range(x*s,(x+rw)*s):
      assert px[xx,yy]==tuple(r["rgb"]),(case["id"],row["dpi"],xx,yy)
      count+=1
  assert count==row["checkedPixels"];checked+=count;images+=1
assert images==16 and checked==94800
print(json.dumps({"selectedImages":images,"probePixelVisits":checked,"passed":True,"renders":0,"productRuns":0}))
