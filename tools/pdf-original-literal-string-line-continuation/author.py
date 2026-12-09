# SPDX-License-Identifier: MIT
from pathlib import Path
import json,hashlib,base64
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
slug="literal-string-line-continuation"
def build():
 W,HT=400,192;bases=[16,144,272];ys=[24,80,136];size=16;advance=24
 subject=[b"(A\\\nA\\\nA)",b"(A\\\rA\\\rA)",b"(A\\\r\nA\\\r\nA)"]
 lines=[b"/DeviceGray cs 0 sc"]
 for y,literal in zip(ys,subject):
  for base,value in [(bases[0],literal),(bases[1],b"<414141>")]:
   lines.append(f"BT /F 16 Tf 8 Tc 0 Tw 100 Tz 0 Ts 0 Tr 1 0 0 1 {base} {y} Tm ".encode()+value+b" Tj ET")
  for x in [272,296,320]:lines.append(f"{x} {y} 16 16 re f".encode())
 lines.append(b"16 176 24 8 re f");stream=b"\n".join(lines)+b"\n";glyph=b"1000 0 0 0 1000 1000 d1\n0 0 1000 1000 re f\n"
 widths=" ".join("1000" if c in [10,13,65,92] else "0" for c in range(10,93))
 objects=[b"<< /Type /Catalog /Pages 2 0 R >>",b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>",b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 400 192] /CropBox [0 0 400 192] /Resources << /Font << /F 5 0 R >> >> /Contents 4 0 R >>",b"<< /Length "+str(len(stream)).encode()+b" >>\nstream\n"+stream+b"endstream",(f"<< /Type /Font /Subtype /Type3 /FontBBox [0 0 1000 1000] /FontMatrix [.001 0 0 .001 0 0] /CharProcs << /square 6 0 R >> /Encoding << /Type /Encoding /Differences [10 /square 13 /square 65 /square 92 /square] >> /FirstChar 10 /LastChar 92 /Widths [{widths}] /Resources << >> >>").encode(),b"<< /Length "+str(len(glyph)).encode()+b" >>\nstream\n"+glyph+b"endstream"]
 pdf=b"%PDF-1.7\n";offsets=[]
 for i,obj in enumerate(objects,1):offsets.append(len(pdf));pdf+=f"{i} 0 obj\n".encode()+obj+b"\nendobj\n"
 xref=len(pdf);pdf+=b"xref\n0 7\n0000000000 65535 f \n"+b"".join(f"{i:010d} 00000 n \n".encode() for i in offsets)+b"trailer\n<< /Size 7 /Root 1 0 R >>\nstartxref\n"+str(xref).encode()+b"\n%%EOF\n"
 regions=[]
 def reg(name,rect,black=False):regions.append(dict(name=name,rect=rect,rgb=[0,0,0] if black else [255,255,255]))
 for row,y in enumerate(ys):
  for panel,base in enumerate(bases):
   for k in range(3):reg(f"r{row}-p{panel}-glyph{k}",[base+24*k+2,y+2,12,12],True)
   for k in range(2):reg(f"r{row}-p{panel}-gap{k}",[base+24*k+18,y+2,4,12])
   reg(f"r{row}-p{panel}-no-extra",[base+66,y+2,60,12]);reg(f"r{row}-p{panel}-above",[base+2,y+18,124,4]);reg(f"r{row}-p{panel}-below",[base+2,y-6,124,4])
 reg("bottom-white",[0,0,400,12]);reg("orientation-bar",[20,178,16,4],True)
 visits=sum(r['rect'][2]*r['rect'][3] for r in regions)
 models={"end_marker_becomes_visible_glyph":[0,24,48,72,96],"end_marker_becomes_blank_advance":[0,48,96],"continuation_drops_following_glyphs":[0]}
 def ink(x,y,pos):
  if 16<=x<40 and 176<=y<184:return True
  for row,yy in enumerate(ys):
   for panel,base in enumerate(bases):
    for dx in pos if panel==0 else [0,24,48]:
     if base+dx<=x<base+dx+16 and yy<=y<yy+16:return True
  return False
 wrong={}
 for n,pos in models.items():
  w=sum(ink(x+.5,y+.5,pos)!=(r['rgb'][0]==0) for r in regions for y in range(r['rect'][1],sum(r['rect'][1::2])) for x in range(r['rect'][0],r['rect'][0]+r['rect'][2]))
  assert w>0;wrong[n]=dict(subject_offsets=pos,wrong72=w,wrong144=w*4)
 oracle=(json.dumps(dict(schema_version=1,id=slug,width=W,height=HT,coordinates="PDF bottom-left; half-open integer guard rectangles",dpis=[72,144],background=[255,255,255,255],regions=regions,models=wrong,scope="Escaped physical LF, CR and CRLF contribute no character or advance. Hex and flat controls. Raster integration only."),indent=2)+"\n").encode()
 template=(P/"author-template.cs.txt").read_text()
 cs=template
 for k,v in {"@@PDF@@":base64.b64encode(pdf).decode(),"@@ORACLE@@":base64.b64encode(oracle).decode(),"@@PDF_HASH@@":H(pdf),"@@ORACLE_HASH@@":H(oracle),"@@VISITS@@":str(visits)}.items():cs=cs.replace(k,v)
 manifest=dict(schema_version=1,batch="ISO-LITERAL-STRING-LINE-CONTINUATION-01",status="frozen before reference capture; later qualification receipt is authoritative",cases=[dict(id=slug,file="original.pdf",sha256=H(pdf),page=0,page_count=1,dpis=[72,144],width=W,height=HT,user_unit=1,license="MIT",contract="Each continued literal resolves to exactly three code65 glyphs with origins16,40,64, matching hex and independent flat controls.",scope="Raster integration; no new lexer, font or upstream visual-row credit")])
 model=dict(status="independent analytic control, not native render",physical_endings=["LF","CR","CRLF"],subject_literal_hex=[s.hex() for s in subject],expected_decoded_hex="414141",glyph_origins=[16,40,64],glyph_size=16,advance=24,objects=6,streams=2,xref_offsets=offsets,startxref=xref,stream_lengths=[len(stream),len(glyph)],guards=len(regions),visits72=visits,visits144=visits*4,models=wrong)
 return {"original.pdf":pdf,"oracle.json":oracle,"LiteralStringLineContinuationTests.cs":cs.encode(),"manifest.json":(json.dumps(manifest,indent=2)+"\n").encode(),"model-proof.json":(json.dumps(model,indent=2)+"\n").encode()}
def main():
 outputs=build();freeze=P/"public-input-hashes.json";meta={n:dict(bytes=len(b),sha256=H(b)) for n,b in outputs.items()}
 if freeze.exists():
  expected=json.loads(freeze.read_text())["files"]
  for n,m in meta.items():assert m==expected[n],n
 for n,b in outputs.items():(P/n).write_bytes(b)
 if not freeze.exists():freeze.write_text(json.dumps(dict(schema_version=1,status="Frozen original before captures",files=meta),indent=2)+"\n")
 print(json.dumps(dict(outputs=len(outputs),all_frozen_hashes_match=True,files=meta)))
if __name__=="__main__":main()
