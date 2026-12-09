# SPDX-License-Identifier: MIT
from pathlib import Path
import json,hashlib,base64,math
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
slug="nonzero-pattern-bbox-restores-caller-ctm"
def build():
 W,HT=256,160;bases=[16,96,176];colors=[[0,0,0],[255,0,0],[0,255,0],[0,0,255]]
 def color(x,y):return colors[(int((y-6)//8)%2)*2+(int((x-4)//8)%2)]
 lines=[]
 for base,name in zip(bases[:2],["Subject","Control"]):
  lines.extend([f"/Pattern cs /{name} scn {base} 64 64 64 re f",f"/DeviceGray cs 0 sc {base+8} 32 40 8 re f"])
 base=176
 for j in range(6,17):
  for i in range(20,31):
   x,y=4+8*i,6+8*j;x0,y0=max(x,base),max(y,64);x1,y1=min(x+8,base+64),min(y+8,128)
   if x0<x1 and y0<y1:
    c=color(x+.5,y+.5);lines.append("/DeviceRGB cs "+" ".join(str(v//255) for v in c)+f" sc {x0} {y0} {x1-x0} {y1-y0} re f")
 lines.extend(["/DeviceGray cs 0 sc 184 32 40 8 re f","16 148 24 8 re f"]);content=("\n".join(lines)+"\n").encode()
 def cell(ox,oy):
  return ("\n".join("/DeviceRGB cs "+" ".join(str(v//255) for v in c)+f" sc {ox+dx} {oy+dy} 8 8 re f" for dx,dy,c in [(0,0,colors[0]),(8,0,colors[1]),(0,8,colors[2]),(8,8,colors[3])])+"\n").encode()
 def stream(b,extra=""):return f"<< {extra} /Length {len(b)} >>\nstream\n".encode()+b+b"endstream"
 def pattern(b,box,matrix):return stream(b,f"/Type /Pattern /PatternType 1 /PaintType 1 /TilingType 1 /BBox [{box}] /XStep 16 /YStep 16 /Matrix [{matrix}] /Resources << >>")
 sb,cb=cell(4,6),cell(0,0)
 objects=[b"<< /Type /Catalog /Pages 2 0 R >>",b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>",b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 256 160] /CropBox [0 0 256 160] /Resources << /Pattern << /Subject 5 0 R /Control 6 0 R >> >> /Contents 4 0 R >>",stream(content),pattern(sb,"4 6 20 22","1 0 0 1 0 0"),pattern(cb,"0 0 16 16","1 0 0 1 4 6")]
 pdf=b"%PDF-1.7\n";offsets=[]
 for i,obj in enumerate(objects,1):offsets.append(len(pdf));pdf+=f"{i} 0 obj\n".encode()+obj+b"\nendobj\n"
 xref=len(pdf);pdf+=b"xref\n0 7\n0000000000 65535 f \n"+b"".join(f"{i:010d} 00000 n \n".encode() for i in offsets)+b"trailer\n<< /Size 7 /Root 1 0 R >>\nstartxref\n"+str(xref).encode()+b"\n%%EOF\n"
 regions=[]
 def reg(n,r,c):regions.append(dict(name=n,rect=r,rgb=c))
 for panel,base in enumerate(bases):
  for iy in range(7):
   for ix in range(7):
    x,y=base+6+8*ix,72+8*iy;reg(f"p{panel}-cell-{ix}-{iy}",[x,y,4,4],color(x+.5,y+.5))
  for n,r,c in [("marker",[base+10,34,36,4],[0,0,0]),("marker-left",[base+2,34,4,4],[255,255,255]),("marker-right",[base+50,34,4,4],[255,255,255]),("marker-below",[base+10,26,36,4],[255,255,255]),("marker-above",[base+10,42,36,4],[255,255,255])]:reg(f"p{panel}-{n}",r,c)
 for k,base in enumerate(bases[:2]):reg(f"gap{k}",[base+68,68,8,56],[255,255,255])
 reg("below-patterns",[12,52,232,4],[255,255,255]);reg("above-patterns",[12,134,232,4],[255,255,255]);reg("bottom-white",[0,0,256,16],[255,255,255]);reg("orientation",[20,150,16,4],[0,0,0])
 def pixel(x,y,shift):
  if 16<=x<40 and 148<=y<156:return [0,0,0]
  for panel,base in enumerate(bases):
   if base<=x<base+64 and 64<=y<128:return color(x,y)
   dx,dy=shift if panel==0 else (0,0)
   if base+8+dx<=x<base+48+dx and 32+dy<=y<40+dy:return [0,0,0]
  return [255,255,255]
 models={}
 for name,shift in {"subject-marker-x-drift":[4,0],"subject-marker-y-drift":[0,6],"subject-marker-xy-drift":[4,6]}.items():
  wrong=sum(pixel(x+.5,y+.5,shift)!=r["rgb"] for r in regions for y in range(r['rect'][1],r['rect'][1]+r['rect'][3]) for x in range(r['rect'][0],r['rect'][0]+r['rect'][2]))
  assert wrong>0;models[name]=dict(subject_marker_shift=shift,wrong72=wrong,wrong144=wrong*4)
 visits=sum(r['rect'][2]*r['rect'][3] for r in regions)
 oracle=(json.dumps(dict(schema_version=1,id=slug,width=W,height=HT,coordinates="PDF bottom-left; half-open integer guard rectangles",dpis=[72,144],background=[255,255,255,255],regions=regions,models=models,scope="A nonzero-origin colored tiling BBox must not leak its internal translation to bare caller markers. Equivalent translated zero-BBox and independent flat controls."),indent=2)+"\n").encode()
 cs=(P/'author-template.cs.txt').read_text()
 for k,v in {"@@PDF@@":base64.b64encode(pdf).decode(),"@@ORACLE@@":base64.b64encode(oracle).decode(),"@@PDF_HASH@@":H(pdf),"@@ORACLE_HASH@@":H(oracle),"@@VISITS@@":str(visits)}.items():cs=cs.replace(k,v)
 manifest=dict(schema_version=1,batch="ISO-NONZERO-PATTERN-BBOX-CALLER-CTM-01",status="frozen before captures; qualification receipt records later measurements",cases=[dict(id=slug,file="original.pdf",sha256=H(pdf),page=0,page_count=1,dpis=[72,144],width=W,height=HT,user_unit=1,license="MIT",contract="Pattern BBox[4 6 20 22] with identity Matrix paints at its defined phase and leaves bare caller markers at their independent page coordinates without explicit q/Q.",scope="Nonzero-BBox pattern-painting implicit state restoration only; narrow tiling-pattern-box association, no full-row or generic phase/reflection credit")])
 model=dict(status="independent analytic control, not native render",objects=6,streams=3,xref_offsets=offsets,startxref=xref,stream_lengths=[len(content),len(sb),len(cb)],subject_bbox=[4,6,20,22],subject_matrix=[1,0,0,1,0,0],control_bbox=[0,0,16,16],control_matrix=[1,0,0,1,4,6],steps=[16,16],panel_bases=bases,markers=[[b+8,32,40,8] for b in bases],flat_control="Explicit intersections of independently enumerated8-unit colored quadrants with the flat panel bounds; no pattern resource used.",bare_marker_no_explicit_save_restore=True,guards=len(regions),visits72=visits,visits144=visits*4,models=models)
 return {"original.pdf":pdf,"oracle.json":oracle,"NonzeroPatternBBoxCallerStateTests.cs":cs.encode(),"manifest.json":(json.dumps(manifest,indent=2)+"\n").encode(),"model-proof.json":(json.dumps(model,indent=2)+"\n").encode()}
def main():
 outputs=build();freeze=P/"public-input-hashes.json";meta={n:dict(bytes=len(b),sha256=H(b)) for n,b in outputs.items()}
 if freeze.exists():
  expected=json.loads(freeze.read_text())["files"]
  for n,m in meta.items():assert m==expected[n],n
 for n,b in outputs.items():(P/n).write_bytes(b)
 if not freeze.exists():freeze.write_text(json.dumps(dict(schema_version=1,status="Frozen original before captures",files=meta),indent=2)+"\n")
 print(json.dumps(dict(outputs=len(outputs),all_frozen_hashes_match=True,files=meta)))
if __name__=="__main__":main()
