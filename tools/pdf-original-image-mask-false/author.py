# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Original PDF corpus contributors
# Original numeric RGB samples and flat rectangles, no external assets.
from pathlib import Path
import json,hashlib
p=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def stream(data,extra=""):
 data=data.encode()if isinstance(data,str)else data
 return f"<< {extra} /Length {len(data)} >>\nstream\n".encode()+data+b"\nendstream"
W,H=336,144
colors=[[255,0,0],[0,0,255],[255,255,255],[0,0,0]]
samples=bytes(v for rgb in colors for v in rgb)
entries="/Type /XObject /Subtype /Image /Width 2 /Height 2 /ColorSpace /DeviceRGB /BitsPerComponent 8 /Interpolate false"
parts=["q","0 g 324 10 6 6 re f"]
panels=[("explicit-false",24),("omitted",136),("flat",248)]
for name,x in panels:
 parts.append(f"q 0 1 0 rg {x-4} 40 72 72 re f")
 if name!="flat":parts.append(f"q 64 0 0 64 {x} 44 cm /{'Explicit'if name=='explicit-false'else'Omitted'} Do Q")
 else:
  for i,rgb in enumerate(colors):
   col,row=i%2,i//2;y=44+(1-row)*32
   parts.append(f"{' '.join(str(v//255)for v in rgb)} rg {x+col*32} {y} 32 32 re f")
 parts.append("Q")
parts.append("Q");content="\n".join(parts)+"\n"
objects=[b"<< /Type /Catalog /Pages 2 0 R >>",b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>",f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {W} {H}] /Resources << /XObject << /Explicit 4 0 R /Omitted 5 0 R >> >> /Contents 6 0 R >>".encode(),stream(samples,entries+" /ImageMask false"),stream(samples,entries),stream(content)]
pdf=bytearray(b"%PDF-1.7\n% Original MIT explicit-false image-mask flag fixture\n");offsets=[]
for i,o in enumerate(objects,1):
 offsets.append(len(pdf));pdf.extend(f"{i} 0 obj\n".encode()+o+b"\nendobj\n")
xref=len(pdf);pdf.extend(b"xref\n0 7\n0000000000 65535 f \n");pdf.extend("".join(f"{o:010d} 00000 n \n"for o in offsets).encode());pdf.extend(f"trailer\n<< /Size 7 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
(p/"original.pdf").write_bytes(pdf)
regions=[dict(id="page-marker",rect=[326,12,2,2],rgb=[0,0,0])]
for name,x in panels:
 for tag,rect,rgb in[("red",[x+8,84,16,16],colors[0]),("blue",[x+40,84,16,16],colors[1]),("white-opaque",[x+8,52,16,16],colors[2]),("black",[x+40,52,16,16],colors[3]),("green-left",[x-3,52,2,48],[0,255,0]),("green-right",[x+65,52,2,48],[0,255,0]),("green-below",[x+8,41,48,2],[0,255,0]),("green-above",[x+8,109,48,2],[0,255,0]),("white-left",[x-8,52,2,48],[255,255,255]),("white-above",[x+8,118,48,2],[255,255,255])]:
  regions.append(dict(id=name+"/"+tag,rect=rect,rgb=rgb))
def predicts(x,y,model):
 if 324<=x<330 and 10<=y<16:return [0,0,0]
 for name,origin in panels:
  if origin-4<=x<origin+68 and 40<=y<112:
   if origin<=x<origin+64 and 44<=y<108:
    if model=="flag-presence-is-stencil"and name=="explicit-false":return [0,255,0]
    col=int((x-origin)//32);row=1-int((y-44)//32);return colors[row*2+col]
   return [0,255,0]
 return [255,255,255]
models={}
for dpi,s in[(72,1),(144,2)]:
 d={}
 for model in("literal","flag-presence-is-stencil"):
  visits=wrong=0
  for reg in regions:
   x,y,w,h=reg["rect"]
   for py in range(y*s,(y+h)*s):
    for px in range(x*s,(x+w)*s):
     visits+=1;wrong+=predicts((px+.5)/s,(py+.5)/s,model)!=reg["rgb"]
  d[model]=dict(visits=visits,wrong=wrong)
 assert d["literal"]["wrong"]==0 and d["flag-presence-is-stencil"]["wrong"]>0
 models[str(dpi)]=d
oracle=dict(id="ISO-IMAGE-MASK-FALSE-01",license="MIT",clause="ISO 32000-1:2008 8.9.2; 8.9.5 Table 89 ImageMask",width=W,height=H,coordinates="PDF points bottom-left",regions=regions,modelChecks=models,samplesRGB=colors,sourceImageSize=[2,2],imageSizePoints=[64,64],scope="Only explicit false versus omitted default for normal opaque RGB image mode, independent of caller nonstroking color. Not new decoding, transform, stencil-polarity, interpolation or upstream-parity coverage.")
(p/"oracle.json").write_text(json.dumps(oracle,indent=2)+"\n");(p/"manifest.json").write_text(json.dumps(dict(cases=[dict(id=oracle["id"],file="original.pdf",sha256=sha(pdf),dpis=[72,144])]),indent=2)+"\n")
frozen={n:dict(bytes=(p/n).stat().st_size,sha256=sha((p/n).read_bytes()))for n in("author.py","original.pdf","oracle.json","manifest.json")};(p/"frozen-before-capture.json").write_text(json.dumps(dict(files=frozen,modelChecks=models,referenceCaptures=0,productExecutions=0),indent=2)+"\n");print(json.dumps(dict(files=frozen,regions=len(regions),modelChecks=models),indent=2))
