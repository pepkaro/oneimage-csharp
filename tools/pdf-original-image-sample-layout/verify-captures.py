# SPDX-License-Identifier: MIT
# Unexecuted frozen verifier for fresh reference PNGs. Python3 + Pillow.
from pathlib import Path
import hashlib,json
from PIL import Image
p=Path(__file__).resolve().parent
manifest=json.loads((p/"capture-plan.json").read_text())
rows=json.loads((p/"captures.json").read_text())["captures"]
cases={x["id"]:x for x in manifest["cases"]}
expected={(cid,dpi,engine) for cid in cases for dpi in [72,144] for engine in ["pdfium","pdfjs","mupdf"]}
keys=[(x["id"],x["dpi"],x["engine"]) for x in rows]
assert len(keys)==len(set(keys))==12 and set(keys)==expected,"Missing, duplicate or unexpected capture"
results=[]
for row in rows:
    case=cases[row["id"]];scale=row["dpi"]//72
    assert row["inputSha256"]==case["pdfSha256"]
    assert row["version"]==manifest["engineVersions"][row["engine"]]
    assert row["page"]==0 and row["annotations"]=="none" and row["background"]==[255,255,255,255]
    assert row["pageBox"]=="CropBox" and row["physicalScale"]==row["dpi"]/72
    png=p/row["png"];assert hashlib.sha256(png.read_bytes()).hexdigest()==row["pngSha256"]
    im=Image.open(png).convert("RGBA");assert im.size==(320*scale,128*scale)
    oracle_path=p/case["oracleFile"];assert hashlib.sha256(oracle_path.read_bytes()).hexdigest()==case["oracleSha256"]
    oracle=json.loads(oracle_path.read_text());wrong=visits=0
    for probe in oracle["regions"]:
        l,b,w,h=probe["rect"];expected_pixel=tuple(probe["rgb"]+[255])
        for value in im.crop((l*scale,(128-b-h)*scale,(l+w)*scale,(128-b)*scale)).getdata():
            visits+=1;wrong+=value!=expected_pixel
    assert visits==oracle["modelChecks"][str(row["dpi"])]["flat"]["visits"]
    results.append({**row,"width":im.width,"height":im.height,"visits":visits,"wrong":wrong})
out={"scope":"Literal opaque interior probes only; no whole-image equality or upstream parity.","captures":results,"allDeclaredInteriorsAgree":all(x["wrong"]==0 for x in results)}
(p/"reference-grading.json").write_text(json.dumps(out,indent=2)+"\n")
assert out["allDeclaredInteriorsAgree"],"Reference hold: preserve original bytes and oracle"
print(json.dumps(out,indent=2))
