# SPDX-License-Identifier: MIT
# Prepared verifier: literal interiors; no render results embedded.
from pathlib import Path
from PIL import Image
import hashlib,json,sys
root=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
freeze=json.loads((root/"public-input-hashes.json").read_text())
for name,info in freeze["files"].items():
 b=(root/name).read_bytes();assert len(b)==info["bytes"] and sha(b)==info["sha256"],name
oracle=json.loads((root/"oracle.json").read_text())
rows=json.loads((root/"reference-renders.json").read_text())["records"]
expected={(e,d,p) for e in ["pdfium","mupdf","pdfjs"] for d in [72,144] for p in [0,1]}
assert len(rows)==12 and {(r["engine"],r["dpi"],r["page"]) for r in rows}==expected,"Missing or duplicate capture"
results=[];negatives=[]
for row in rows:
 assert row["same_document"] and row["page_order"]==[0,1]
 assert row["input_sha256"]==freeze["files"]["original.pdf"]["sha256"]
 b=(root/row["output"]).read_bytes();assert sha(b)==row["sha256"]
 im=Image.open(root/row["output"]).convert("RGBA");s=row["dpi"]//72
 page=oracle["pages"][row["page"]];size=(292*s,120*s)
 if im.size!=size:
  results.append(dict(engine=row["engine"],dpi=row["dpi"],page=row["page"],status="held-dimensions",actual=list(im.size),expected=list(size)));continue
 records=[];omitted=0;inverse=0
 for r in page["regions"]:
  x,y,w,h=r["rect"]
  data=tuple(im.crop((x*s,(120-y-h)*s,(x+w)*s,(120-y)*s)).get_flattened_data())
  expected_rgba=tuple(r["rgb"]+[255])
  wrong=sum(v!=expected_rgba for v in data)
  records.append(dict(name=r["name"],wrong=wrong,visits=len(data)))
  # The frozen incorrect models are compared against captured subject interiors.
  if r["name"].startswith("glyph-") and r["name"][-1:] in ["0","1"] and r["name"].count("-")==2:
   omitted+=sum(v!=(255,0,255,255) for v in data)
   ix=int(r["name"].split("-")[1]);iy=int(r["name"].split("-")[2])
   inverted=([(255,0,0),(0,255,0),(0,0,255)] if iy==0 else [(255,255,255),(0,0,0),(255,255,0)])[ix]+(255,)
   inverse+=sum(v!=inverted for v in data)
 visits=sum(r["visits"] for r in records);assert visits==page["visits72"]*s*s
 results.append(dict(engine=row["engine"],dpi=row["dpi"],page=row["page"],wrong=sum(r["wrong"] for r in records),visits=visits,regions=records))
 negatives.append(dict(engine=row["engine"],dpi=row["dpi"],page=row["page"],omitted_font_image_wrong=omitted,row_inversion_wrong=inverse,expected_wrong=216*s*s))
agreement=all(r.get("wrong")==0 for r in results)
negative_ok=all(n["row_inversion_wrong"]==n["expected_wrong"] and n["omitted_font_image_wrong"]==n["expected_wrong"] for n in negatives)
out=dict(agreement=agreement,negative_controls_fail=negative_ok,records=results,model_comparisons=negatives,scope="Declared opaque interiors/dimensions only; same-open-document page0 thenpage1; not whole-raster or upstream scene parity")
(root/"reference-grading.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(dict(captures=len(results),agreement=agreement,negative_controls_fail=negative_ok)))
sys.exit(0 if agreement and negative_ok else 2)
