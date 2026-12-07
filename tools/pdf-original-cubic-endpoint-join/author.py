# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Original PDF corpus contributors
# Original numeric geometry only. No external PDF, image or font input.
from pathlib import Path
import hashlib,json,math
p=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
W,H=648,144
cells=[("curve-miter",24),("straight-miter",132),("flat-miter",240),("curve-bevel",348),("flat-bevel",456),("chord-negative",564)]
parts=["q 0 G 0 g 20 w 0 J 10 M","634 8 6 6 re f"]
for name,x in cells:
 y=20;parts.append("q")
 if name.startswith("curve"):
  j=2 if name=="curve-bevel" else 0
  parts.append(f"{j} j {x} {y} m {x} {y+24} {x+24} {y+48} {x+48} {y+48} c {x+48} {y+96} l S")
 elif name=="straight-miter":
  parts.append(f"0 j {x} {y+48} m {x+48} {y+48} l {x+48} {y+96} l S")
 elif name=="chord-negative":
  parts.append(f"0 j {x} {y} m {x+48} {y+48} l {x+48} {y+96} l S")
 else:
  parts.append(f"{x} {y+38} 48 20 re {x+38} {y+48} 20 48 re f")
  if name=="flat-miter":parts.append(f"{x+48} {y+38} 10 10 re f")
  else:parts.append(f"{x+48} {y+48} m {x+48} {y+38} l {x+58} {y+48} l h f")
 parts.append("Q")
parts.append("Q");content=("\n".join(parts)+"\n").encode()
objects=[b"<< /Type /Catalog /Pages 2 0 R >>",b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>",f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {W} {H}] /Resources << >> /Contents 4 0 R >>".encode(),f"<< /Length {len(content)} >>\nstream\n".encode()+content+b"endstream"]
pdf=bytearray(b"%PDF-1.7\n% Original MIT cubic endpoint-tangent join fixture\n");offsets=[]
for i,o in enumerate(objects,1):
 offsets.append(len(pdf));pdf.extend(f"{i} 0 obj\n".encode()+o+b"\nendobj\n")
xref=len(pdf);pdf.extend(b"xref\n0 5\n0000000000 65535 f \n")
pdf.extend("".join(f"{o:010d} 00000 n \n" for o in offsets).encode());pdf.extend(f"trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
(p/"original.pdf").write_bytes(pdf)
regions=[dict(id="page-marker",rect=[636,10,2,2],rgb=[0,0,0])]
for name,x in cells:
 for tag,rect,black in [("miter-only",[55,39,2,2],name in ("curve-miter","straight-miter","flat-miter")),("common-join",[50,45,2,2],True),("following-stem",[44,64,6,20],True),("right-exterior",[62,41,3,3],False),("below-exterior",[54,32,4,2],False),("past-butt-end",[44,100,6,3],False),("paper-gap",[70,80,3,3],False)]:
  a,b,w,h=([56,39,1,2] if name=="chord-negative" and tag=="miter-only" else rect);regions.append(dict(id=name+"/"+tag,rect=[x+a,20+b,w,h],rgb=[0,0,0]if black else[255,255,255]))
# Independently bounded corner models; only these flat join/stem regions are probed.
# True endpoint derivative 3*(P3-P2)=(72,0), so miter outer edges x=58,y=38.
# Chord is (48,48), whose lower offset is y=x-10*sqrt(2).
def corner(name,u,v,model):
 if model=="chord-for-tangent" and name=="curve-miter":name="chord-negative"
 if model=="bevel-for-miter" and name=="curve-miter":name="curve-bevel"
 if 38<=u<58 and 48<=v<96:return True
 if name=="chord-negative":
  return 48<=u<58 and v>=u-10*math.sqrt(2) and v<48
 if name in ("curve-miter","straight-miter","flat-miter"):
  return 48<=u<58 and 38<=v<48
 return 48<=u<58 and 38<=v<48 and v>=u-10
models={}
for dpi,s in [(72,1),(144,2)]:
 d={}
 for model in ("literal","chord-for-tangent","bevel-for-miter"):
  visits=wrong=0
  for reg in regions:
   x,y,w,h=reg["rect"];want=reg["rgb"]==[0,0,0]
   for py in range(y*s,(y+h)*s):
    for px in range(x*s,(x+w)*s):
     a,b=(px+.5)/s,(py+.5)/s
     if reg["id"]=="page-marker":got=True
     else:
      name=reg["id"].split("/")[0];origin=dict(cells)[name];got=corner(name,a-origin,b-20,model)
     visits+=1;wrong+=got!=want
  d[model]=dict(visits=visits,wrong=wrong)
 assert d["literal"]["wrong"]==0 and d["chord-for-tangent"]["wrong"]>0 and d["bevel-for-miter"]["wrong"]>0
 models[str(dpi)]=d
oracle=dict(id="ISO-CUBIC-ENDPOINT-JOIN-01",revision=2,probeCorrection="Only chord-negative/miter-only moved from local [55,39,2,2] to [56,39,1,2]. Original crossed y=x-10*sqrt(2). New pixel squares satisfy y<=41 < 56-10*sqrt(2)=41.8578, a minimum normal margin of 0.6066 point. Rejected revision and captures retained separately; no product grade on revision 1.",license="MIT",clauses=["ISO 32000-1:2008 8.5.2.2","8.5.3.2","8.4.3.4 Table 55"],width=W,height=H,coordinates="PDF points bottom-left",regions=regions,modelChecks=models,math=dict(P0=[0,0],P1=[0,24],P2=[24,48],P3=[48,48],following=[48,96],endpointDerivative=[72,0],endpointChord=[48,48],strokeWidth=20,miterOuterCorner=[58,38],chordLowerOffset="y=x-10*sqrt(2)",scope="Only join/stem flat interiors are scored; no cubic silhouette, approximation flatness or edge equivalence claim."))
(p/"oracle.json").write_text(json.dumps(oracle,indent=2)+"\n")
(p/"manifest.json").write_text(json.dumps(dict(cases=[dict(id=oracle["id"],file="original.pdf",sha256=sha(pdf),dpis=[72,144])]),indent=2)+"\n")
frozen={n:dict(bytes=(p/n).stat().st_size,sha256=sha((p/n).read_bytes()))for n in ("author.py","original.pdf","oracle.json","manifest.json")}
(p/"frozen-before-capture.json").write_text(json.dumps(dict(files=frozen,modelChecks=models,referenceCaptures=0,productExecutions=0),indent=2)+"\n")
print(json.dumps(dict(files=frozen,modelChecks=models,regions=len(regions)),indent=2))
