# SPDX-License-Identifier: MIT
# Frozen literal verifier for this static-display annotation batch.
from pathlib import Path
import hashlib,json
from PIL import Image
ROOT=Path(__file__).resolve().parent
plan=json.loads((ROOT/"capture-plan.json").read_text());cases={c["id"]:c for c in plan["cases"]}
rows=json.loads((ROOT/"captures.json").read_text())["captures"]
keys=[(r["id"],r["dpi"],r["engine"]) for r in rows]
expected={(cid,dpi,engine) for cid in cases for dpi in (72,144) for engine in ("pdfium","mupdf","pdfjs")}
assert len(keys)==len(set(keys))==12 and set(keys)==expected,"Missing, duplicate or unexpected capture"
results=[]
for row in rows:
    case=cases[row["id"]];scale=row["dpi"]//72
    assert row["version"]==plan["engineVersions"][row["engine"]] and row["inputSha256"]==case["pdfSha256"]
    assert row["page"]==0 and row["annotations"]=="view" and row["intent"]=="display"
    assert row["background"]==[255,255,255,255] and row["pageBox"]=="CropBox" and row["physicalScale"]==row["dpi"]/72
    png=ROOT/row["png"];assert hashlib.sha256(png.read_bytes()).hexdigest()==row["pngSha256"]
    im=Image.open(png).convert("RGBA");assert im.size==tuple(case["expectedSizes"][str(row["dpi"])])
    op=ROOT/case["oracleFile"];assert hashlib.sha256(op.read_bytes()).hexdigest()==case["oracleSha256"]
    oracle=json.loads(op.read_text());visits=wrong=0;failures=[]
    for reg in oracle["regions"]:
        l,b,w,h=reg["rect"];want=tuple(reg["rgb"]+[255]);bad=0
        for pixel in im.crop((l*scale,(112-b-h)*scale,(l+w)*scale,(112-b)*scale)).getdata():
            visits+=1;bad+=pixel!=want
        wrong+=bad
        if bad:failures.append({"id":reg["id"],"rect":reg["rect"],"expected":list(want),"wrong":bad})
    assert visits==oracle["modelChecks"][str(row["dpi"])]["flat"]["visits"]
    results.append({**row,"width":im.width,"height":im.height,"visits":visits,"wrong":wrong,"failures":failures})
out={"scope":"Exact opaque interior guards only; static display AP, no print or interaction proof.","captures":results,"allDeclaredInteriorsAgree":all(r["wrong"]==0 for r in results)}
(ROOT/"reference-grading.json").write_text(json.dumps(out,indent=2)+"\n")
assert out["allDeclaredInteriorsAgree"],"Reference hold: preserve inputs and oracle"
print(json.dumps({"captures":len(results),"allDeclaredInteriorsAgree":True}))
