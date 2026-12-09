# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json,sys
p=Path(__file__).resolve().parent
oracle=json.loads((p/"oracle.json").read_text())
freeze=json.loads((p/"public-input-hashes.json").read_text())
for name,meta in freeze["files"].items():
 b=(p/name).read_bytes()
 assert len(b)==meta["bytes"] and hashlib.sha256(b).hexdigest()==meta["sha256"],name
renders=json.loads((p/"reference-renders.json").read_text())
rows=renders["records"]
assert len(rows)==6 and {(r["engine"],r["dpi"]) for r in rows}=={(e,d) for e in ["pdfium","mupdf","pdfjs"] for d in [72,144]}
for row in rows:
 assert row["input_sha256"]==hashlib.sha256((p/"original.pdf").read_bytes()).hexdigest() and row["page"]==0
result=[]
for row in rows:
 f=p/row["output"];b=f.read_bytes();assert hashlib.sha256(b).hexdigest()==row["sha256"]
 im=Image.open(f).convert("RGBA");s=row["dpi"]//72
 expected_size=(oracle['width']*s,oracle['height']*s)
 if im.size!=expected_size:
  result.append(dict(**row,visits=0,wrong=None,regions=[],dimension_match=False,expected_size=list(expected_size),actual_size=list(im.size),status='held-size-mismatch-no-pixel-grade'))
  continue
 counts=[];visits=0
 for reg in oracle["regions"]:
  x,y,w,h=reg["rect"]; pixels=im.crop((x*s,(oracle["height"]-y-h)*s,(x+w)*s,(oracle["height"]-y)*s))
  wrong=sum(pixel!=tuple(reg["rgb"]+[255]) for pixel in pixels.get_flattened_data())
  visits+=w*h*s*s
  counts.append(dict(id=reg["name"],wrong=wrong,visits=w*h*s*s))
 result.append(dict(**row,visits=visits,wrong=sum(c["wrong"] for c in counts),regions=counts))
out=dict(scope="Frozen preference between two standard supported blend modes in reversed BM arrays; named modes and independent flat endpoint controls; opaque interiors only; narrow issue11279 behavior correspondence, no exact full scene or full-row credit",records=result,agreement=all(r.get('dimension_match',True) and r['wrong']==0 for r in result))
(p/"reference-grading.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(dict(captures=len(result),agreement=out["agreement"],wrong=[dict(engine=r["engine"],dpi=r["dpi"],wrong=r["wrong"]) for r in result]),indent=2))
sys.exit(0 if out["agreement"] else 2)
