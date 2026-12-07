# SPDX-License-Identifier: MIT
from pathlib import Path
import json,hashlib
from PIL import Image
p=Path(__file__).resolve().parent
plan=json.loads((p/"capture-plan.json").read_text())
assert hashlib.sha256((p/plan["pdfFile"]).read_bytes()).hexdigest()==plan["pdfSha256"]
ob=(p/plan["oracleFile"]).read_bytes();assert hashlib.sha256(ob).hexdigest()==plan["oracleSha256"]
o=json.loads(ob);rows=json.loads((p/"captures.json").read_text())["captures"]
keys={(r["id"],r["dpi"],r["engine"]) for r in rows}
assert len(rows)==len(keys)==6 and keys=={(plan["id"],d,e) for d in (72,144) for e in ("pdfium","pdfjs","mupdf")}
results=[]
for r in rows:
    s=r["dpi"]//72
    assert r["inputSha256"]==plan["pdfSha256"] and r["page"]==0
    assert r["version"]==plan["referenceVersions"][r["engine"]]
    assert r["annotations"]=="view" and r["intent"]=="display"
    assert r["background"]==[255,255,255,255] and r["pageBox"]=="CropBox" and r["physicalScale"]==s
    f=p/r["png"];assert hashlib.sha256(f.read_bytes()).hexdigest()==r["pngSha256"]
    im=Image.open(f).convert("RGBA");assert im.size==(320*s,160*s)
    wrong=visits=0;failures=[]
    for reg in o["regions"]:
        l,b,w,h=reg["rect"];want=tuple(reg["rgb"]+[255]);bad=0
        for pixel in im.crop((l*s,(160-b-h)*s,(l+w)*s,(160-b)*s)).getdata():
            visits+=1;bad+=pixel!=want
        wrong+=bad
        if bad:failures.append({"id":reg["id"],"wrong":bad})
    assert visits==o["modelChecks"][str(r["dpi"])]["literal"]["visits"]
    results.append({**r,"width":im.width,"height":im.height,"visits":visits,"wrong":wrong,"failures":failures})
out={"scope":"Frozen opaque interior guards, static display only","captures":results,"allDeclaredInteriorsAgree":all(r["wrong"]==0 for r in results)}
(p/"reference-grading.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps({"captures":len(results),"wrong":sum(r["wrong"] for r in results),"allDeclaredInteriorsAgree":out["allDeclaredInteriorsAgree"]}))
assert out["allDeclaredInteriorsAgree"],"Reference hold; preserve unchanged original and oracle"
