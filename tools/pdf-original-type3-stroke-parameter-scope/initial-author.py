# SPDX-License-Identifier: MIT
from pathlib import Path
import json,hashlib,base64
P=Path(__file__).resolve().parent;H=lambda b:hashlib.sha256(b).hexdigest();slug="type3-stroke-parameter-scope"
def build():
 W,HT=416,160;bases=[16,152,288];lines=[]
 for panel,base in enumerate(bases[:2]):
  lines.append(f"q 1 0 0 1 {base} 0 cm 0 g 0 G 4 w 0 J 0 j 10 M [] 0 d".encode())
  lines.append(b"BT /F 32 Tf 0 Tc 0 Tw 100 Tz 0 Ts 0 Tr 1 0 0 1 0 88 Tm (A) Tj ET")
  if panel==1:lines.append(b"4 w 0 J 0 j 10 M [] 0 d")
  lines.append(b"0 48 m 96 48 l S Q")
 for x,y,w,h in [(4,92,8,8),(20,92,8,8),(0,46,96,4)]:lines.append(f"0 g {288+x} {y} {w} {h} re f".encode())
 lines.append(b"0 g 16 144 24 8 re f");content=b"\n".join(lines)+b"\n"
 glyph=b"1000 0 125 125 875 375 d1\n250 w 0 J 0 j 10 M [250 250] 0 d\n125 250 m 875 250 l S\n"
 def stream(b):return f"<< /Length {len(b)} >>\nstream\n".encode()+b+b"\nendstream"
 objects=[b"<< /Type /Catalog /Pages 2 0 R >>",b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>",b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 416 160] /CropBox [0 0 416 160] /Resources << /Font << /F 5 0 R >> >> /Contents 4 0 R >>",stream(content),b"<< /Type /Font /Subtype /Type3 /FontBBox [125 125 875 375] /FontMatrix [.001 0 0 .001 0 0] /CharProcs << /bar 6 0 R >> /Encoding << /Type /Encoding /Differences [65 /bar] >> /FirstChar 65 /LastChar 65 /Widths 7 0 R /Resources << >> >>",stream(glyph),b"[1000]"]
 objects=[obj.replace(b" /",b"\n/") if b"stream\n" not in obj else obj for obj in objects]
 pdf=b"%PDF-1.7\n%\xe2\xe3\xcf\xd3\n";offsets=[]
 for i,obj in enumerate(objects,1):offsets.append(len(pdf));pdf+=f"{i} 0 obj\n".encode()+obj+b"\nendobj\n"
 xref=len(pdf);pdf+=b"xref\n0 8\n0000000000 65535 f \n"+b"".join(f"{i:010d} 00000 n \n".encode() for i in offsets)+b"trailer\n<< /Size 8 /Root 1 0 R >>\nstartxref\n"+str(xref).encode()+b"\n%%EOF\n"
 regions=[]
 def reg(n,r,c):regions.append(dict(name=n,rect=r,rgb=[c]*3))
 for panel,base in enumerate(bases):
  for name,x,c in [('glyph-ink0',6,0),('glyph-gap',14,255),('glyph-ink1',22,0)]:reg(f"p{panel}-{name}",[base+x,94,4,4],c)
  reg(f"p{panel}-glyph-above",[base,104,32,4],255);reg(f"p{panel}-glyph-below",[base,84,32,4],255)
  for k in range(12):reg(f"p{panel}-caller-core{k}",[base+2+8*k,47,4,2],0)
  for name,y,h in [('thin-lower',44,1),('thin-upper',51,1),('far-lower',36,4),('far-upper',56,4)]:reg(f"p{panel}-{name}",[base+2,y,92,h],255)
  reg(f"p{panel}-caller-left",[base-4,47,2,2],255);reg(f"p{panel}-caller-right",[base+98,47,2,2],255)
 reg("orientation",[20,146,16,4],0);reg("bottom-white",[0,0,416,16],255)
 def pixel(x,y,mode="correct"):
  if 16<=x<40 and 144<=y<152:return [0]*3
  for panel,base in enumerate(bases):
   xx=x-base
   if ((4<=xx<12 or 20<=xx<28) and 92<=y<100):return [0]*3
   half=4 if panel==0 and mode in ["glyph-device-width-retained","glyph-device-width-and-dash-retained"] else 2
   dash=not(panel==0 and mode in ["glyph-device-dash-retained","glyph-device-width-and-dash-retained"]) or (xx%16<8)
   if 0<=xx<96 and 48-half<=y<48+half and dash:return [0]*3
  return [255]*3
 models={}
 for n in ["glyph-device-width-retained","glyph-device-dash-retained","glyph-device-width-and-dash-retained"]:
  counts={}
  for s in [1,2]:
   wrong=sum(pixel((xx+.5)/s,(yy+.5)/s,n)!=q['rgb'] for q in regions for yy in range(q['rect'][1]*s,(q['rect'][1]+q['rect'][3])*s) for xx in range(q['rect'][0]*s,(q['rect'][0]+q['rect'][2])*s))
   assert wrong>0;counts["wrong"+str(72*s)]=wrong
  models[n]=counts
 visits=sum(q['rect'][2]*q['rect'][3] for q in regions)
 oracle=(json.dumps(dict(schema_version=1,id=slug,width=W,height=HT,coordinates="PDF bottom-left; half-open integer guard rectangles",dpis=[72,144],background=[255,255,255,255],regions=regions,models=models,scope="A valid stroked d1 glyph initializes its own width/cap/join/dash, but the following page stroke retains caller width4 and solid dash without a page reset. Explicit-reset and independent flat controls. No generic clip, q/Q, glyph metrics or upstream visual credit."),indent=2)+"\n").encode()
 cs=(P/'author-template.cs.txt').read_text()
 for k,v in {"@@PDF@@":base64.b64encode(pdf).decode(),"@@ORACLE@@":base64.b64encode(oracle).decode(),"@@PDF_HASH@@":H(pdf),"@@ORACLE_HASH@@":H(oracle),"@@VISITS@@":str(visits)}.items():cs=cs.replace(k,v)
 manifest=dict(schema_version=1,batch="ISO-TYPE3-STROKE-PARAMETER-SCOPE-01",status="Frozen before captures; later qualification receipt records actual results",cases=[dict(id=slug,file="original.pdf",sha256=H(pdf),page=0,page_count=1,dpis=[72,144],width=W,height=HT,user_unit=1,license="MIT",contract="Glyph stroke width250 and dash250/250 map to8-point local strokes; after the glyph, caller width4 and solid dash still govern the page stroke.",scope="Stroke-parameter isolation across Type3 invocation only; no generic glyph clip, q/Q, stroke math, font-design or upstream visual credit")])
 model=dict(status="Independent analytic model, not native render",objects=7,streams=3,xref_offsets=offsets,startxref=xref,stream_lengths=[len(content),len(glyph)],panel_bases=bases,font_matrix=[.001,0,0,.001,0,0],font_size=32,glyph_width=1000,glyph_bbox=[125,125,875,375],glyph_stroke_width=250,glyph_dash=[250,250],glyph_stroke_device_width=8,glyph_device_dash=[8,8],glyph_device_rectangles=[[4,92,8,8],[20,92,8,8]],caller_width=4,caller_dash=[],caller_line=[0,48,96,48],caller_flat_rect=[0,46,96,4],all_glyph_stroke_parameters_initialized=True,guards=len(regions),visits72=visits,visits144=visits*4,models=models)
 return {"original.pdf":pdf,"oracle.json":oracle,"Type3StrokeParameterScopeTests.cs":cs.encode(),"manifest.json":(json.dumps(manifest,indent=2)+"\n").encode(),"model-proof.json":(json.dumps(model,indent=2)+"\n").encode()}
def main():
 outputs=build();freeze=P/'public-input-hashes.json';meta={n:dict(bytes=len(b),sha256=H(b)) for n,b in outputs.items()}
 if freeze.exists():
  expected=json.loads(freeze.read_text())['files']
  for n,m in meta.items():assert m==expected[n],n
 for n,b in outputs.items():(P/n).write_bytes(b)
 if not freeze.exists():freeze.write_text(json.dumps(dict(schema_version=1,status="Original frozen before captures",files=meta),indent=2)+"\n")
 print(json.dumps(dict(outputs=len(outputs),all_frozen_hashes_match=True,files=meta)))
if __name__=="__main__":main()
