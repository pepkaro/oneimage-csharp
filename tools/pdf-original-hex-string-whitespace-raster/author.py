# SPDX-License-Identifier: MIT
from pathlib import Path
import json,hashlib,base64
P=Path(__file__).resolve().parent;H=lambda b:hashlib.sha256(b).hexdigest()
slug="hex-string-whitespace-raster"
def build():
 W,HT=528,192;bases=[16,144,272,400];ys=[24,80,136]
 values=[b"<4 1 0 A 4 1>",b"<4\t1\t0\fA\t4\f1>",b"<4\r1\n0\r\nA\n4\r1>"]
 lines=[b"0 g"]
 for y,value in zip(ys,values):
  for base,token in [(16,value),(144,b"<410A41>"),(400,b"<410D41>")]:
   lines.append(f"BT /F 16 Tf 8 Tc 0 Tw 100 Tz 0 Ts 0 Tr 1 0 0 1 {base} {y} Tm ".encode()+token+b" Tj ET")
  for x,dy,h in [(272,0,16),(296,0,8),(320,0,16)]:lines.append(f"{x} {y+dy} 16 {h} re f".encode())
 lines.append(b"16 176 24 8 re f");content=b"\n".join(lines)+b"\n"
 glyphs=[b"1000 0 0 0 1000 1000 d1\n0 0 1000 1000 re f\n",b"1000 0 0 0 1000 500 d1\n0 0 1000 500 re f\n",b"1000 0 0 500 1000 1000 d1\n0 500 1000 500 re f\n"]
 widths=" ".join("1000" if c in [10,13,65] else "0" for c in range(10,66))
 def stream(b):return f"<< /Length {len(b)} >>\nstream\n".encode()+b+b"endstream"
 objects=[b"<< /Type /Catalog /Pages 2 0 R >>",b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>",b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 528 192] /CropBox [0 0 528 192] /Resources << /Font << /F 5 0 R >> >> /Contents 4 0 R >>",stream(content),f"<< /Type /Font /Subtype /Type3 /FontBBox [0 0 1000 1000] /FontMatrix [.001 0 0 .001 0 0] /CharProcs << /full 6 0 R /lower 7 0 R /upper 8 0 R >> /Encoding << /Type /Encoding /Differences [10 /lower 13 /upper 65 /full] >> /FirstChar 10 /LastChar 65 /Widths [{widths}] /Resources << >> >>".encode(),*[stream(g) for g in glyphs]]
 pdf=b"%PDF-1.7\n";offsets=[]
 for i,obj in enumerate(objects,1):offsets.append(len(pdf));pdf+=f"{i} 0 obj\n".encode()+obj+b"\nendobj\n"
 xref=len(pdf);pdf+=b"xref\n0 9\n0000000000 65535 f \n"+b"".join(f"{i:010d} 00000 n \n".encode() for i in offsets)+b"trailer\n<< /Size 9 /Root 1 0 R >>\nstartxref\n"+str(xref).encode()+b"\n%%EOF\n"
 regions=[]
 def reg(n,r,ink=False):regions.append(dict(name=n,rect=r,rgb=[0,0,0] if ink else [255,255,255]))
 for row,y in enumerate(ys):
  for panel,base in enumerate(bases):
   for k in [0,2]:reg(f"r{row}-p{panel}-full{k}",[base+24*k+2,y+2,12,12],True)
   reg(f"r{row}-p{panel}-middle-lower",[base+26,y+2,12,4],panel!=3)
   reg(f"r{row}-p{panel}-middle-upper",[base+26,y+10,12,4],panel==3)
   for k in range(2):reg(f"r{row}-p{panel}-gap{k}",[base+24*k+18,y+2,4,12])
   reg(f"r{row}-p{panel}-no-extra",[base+66,y+2,60,12])
   reg(f"r{row}-p{panel}-above",[base+2,y+18,124,4]);reg(f"r{row}-p{panel}-below",[base+2,y-6,124,4])
 reg("bottom-white",[0,0,528,12]);reg("orientation",[20,178,16,4],True)
 def glyph_shape(code):return (0,16) if code==65 else ((0,8) if code==10 else (8,16))
 def pixel(x,y,mode="correct"):
  if 16<=x<40 and 176<=y<184:return [0,0,0]
  for row,yy in enumerate(ys):
   for panel,base in enumerate(bases):
    codes=[65,13 if panel==3 else 10,65]
    if panel==0:
     if mode=="phantom-middle-glyph":codes=[65,10,10,65]
     if mode=="wrong-middle-glyph":codes=[65,13,65]
     if mode=="middle-glyph-blank":codes=[65,0,65]
    for k,code in enumerate(codes):
     a,b=glyph_shape(code)
     if code==0:continue
     if base+24*k<=x<base+24*k+16 and yy+a<=y<yy+b:return [0,0,0]
  return [255,255,255]
 models={}
 for n in ["phantom-middle-glyph","wrong-middle-glyph","middle-glyph-blank"]:
  wrong=sum(pixel(x+.5,y+.5,n)!=r['rgb'] for r in regions for y in range(r['rect'][1],r['rect'][1]+r['rect'][3]) for x in range(r['rect'][0],r['rect'][0]+r['rect'][2]))
  assert wrong>0;models[n]=dict(wrong72=wrong,wrong144=4*wrong)
 visits=sum(r['rect'][2]*r['rect'][3] for r in regions)
 oracle=(json.dumps(dict(schema_version=1,id=slug,width=W,height=HT,coordinates="PDF bottom-left; half-open integer guard rectangles",dpis=[72,144],background=[255,255,255,255],regions=regions,models=models,scope="Whitespace is ignored even between hexadecimal nibbles; every complete even-length subject yields410A41. Compact hex and independent flat controls match; contrasting410D41 remains distinct."),indent=2)+"\n").encode()
 cs=(P/'author-template.cs.txt').read_text()
 for k,v in {"@@PDF@@":base64.b64encode(pdf).decode(),"@@ORACLE@@":base64.b64encode(oracle).decode(),"@@PDF_HASH@@":H(pdf),"@@ORACLE_HASH@@":H(oracle),"@@VISITS@@":str(visits)}.items():cs=cs.replace(k,v)
 manifest=dict(schema_version=1,batch="ISO-HEX-STRING-WHITESPACE-RASTER-01",status="Frozen before captures; qualification receipt records later results",cases=[dict(id=slug,file="original.pdf",sha256=H(pdf),page=0,page_count=1,dpis=[72,144],width=W,height=HT,user_unit=1,license="MIT",contract="Space, HT/FF and CR/LF/CRLF between nibbles yield410A41, equal to compact hex and flat controls and distinct from410D41.",scope="Even-length hexadecimal-string whitespace raster integration only; no odd-nibble, literal-EOL, font-metric, lexer-unit or upstream visual credit")])
 model=dict(status="Independent analytic model, not native rendering",objects=8,streams=4,xref_offsets=offsets,startxref=xref,stream_lengths=[len(content)]+[len(g) for g in glyphs],rows=ys,panel_bases=bases,subject_hex_tokens=[v.hex() for v in values],expected_decoded_hex="410a41",CR_control_hex="410d41",glyph_size=16,advance=24,glyph_shapes=dict(code65=[0,0,16,16],code10=[0,0,16,8],code13=[0,8,16,8]),guards=len(regions),visits72=visits,visits144=4*visits,models=models)
 return {"original.pdf":pdf,"oracle.json":oracle,"HexStringWhitespaceRasterTests.cs":cs.encode(),"manifest.json":(json.dumps(manifest,indent=2)+"\n").encode(),"model-proof.json":(json.dumps(model,indent=2)+"\n").encode()}
def main():
 outputs=build();freeze=P/'public-input-hashes.json';meta={n:dict(bytes=len(b),sha256=H(b)) for n,b in outputs.items()}
 if freeze.exists():
  expected=json.loads(freeze.read_text())['files']
  for n,m in meta.items():assert m==expected[n],n
 for n,b in outputs.items():(P/n).write_bytes(b)
 if not freeze.exists():freeze.write_text(json.dumps(dict(schema_version=1,status="Original frozen before captures",files=meta),indent=2)+"\n")
 print(json.dumps(dict(outputs=len(outputs),all_frozen_hashes_match=True,files=meta)))
if __name__=="__main__":main()
