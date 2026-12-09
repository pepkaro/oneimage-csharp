# SPDX-License-Identifier: MIT
from pathlib import Path
import json,hashlib,base64
P=Path(__file__).resolve().parent;H=lambda b:hashlib.sha256(b).hexdigest()
slug="literal-octal-digit-boundaries";W,HT=640,128;y=48;bases=[16,224,432];codes=[7,90,33,90,65,50,66,55]
# Hand-chosen shapes, not glyphs borrowed from an external font.
patterns={7:1,33:2,50:3,55:4,65:5,66:6,90:7}
def rects(code):
 if code not in patterns:return []
 bits=patterns[code];a=[[0,0,4,20]]
 for bit,r in [(1,[6,0,4,8]),(2,[12,0,4,8]),(4,[6,12,4,8])]:
  if bits&bit:a.append(r)
 return a
def build():
 literal=rb"(\7Z\41Z\1012\1027)";expected=bytes(codes)
 content=b"q\n0 g\n20 112 16 4 re f\n"
 content+=f"BT /F 20 Tf 1 0 0 1 {bases[0]} {y} Tm ".encode()+literal+b" Tj ET\n"
 content+=f"BT /F 20 Tf 1 0 0 1 {bases[1]} {y} Tm <{expected.hex()}> Tj ET\n".encode()
 for k,code in enumerate(codes):
  for x,yy,w,h in rects(code):content+=f"{bases[2]+24*k+x} {y+yy} {w} {h} re f\n".encode()
 content+=b"Q\n"
 def stream(data):return b"<< /Length "+str(len(data)).encode()+b" >>\nstream\n"+data+b"\nendstream"
 order=sorted(patterns);charprocs=" ".join(f"/g{c} {6+i} 0 R" for i,c in enumerate(order));diffs=" ".join(f"{c} /g{c}" for c in order)
 objects=[b"<< /Type /Catalog /Pages 2 0 R >>",b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>",b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 640 128] /CropBox [0 0 640 128] /Resources << /Font << /F 5 0 R >> >> /Contents 4 0 R >>",stream(content),f"<< /Type /Font /Subtype /Type3 /FontBBox [0 0 800 1000] /FontMatrix [.001 0 0 .001 0 0] /CharProcs << {charprocs} >> /Encoding << /Type /Encoding /Differences [{diffs}] >> /FirstChar 7 /LastChar 90 /Widths [{' '.join(['1200']*84)}] /Resources << >> >>".encode()]
 for c in order:
  body=b"1200 0 0 0 800 1000 d1\n"
  for x,yy,w,h in rects(c):body+=f"{x*50} {yy*50} {w*50} {h*50} re f\n".encode()
  objects.append(stream(body))
 # Short dictionary lines plus a binary marker, even though all artwork streams are ASCII.
 objects=[o.replace(b" /",b"\n/") if b"stream\n" not in o else o for o in objects]
 # Widths are split without changing their84 literal values.
 objects[4]=objects[4].replace(b"1200 1200 1200 1200 1200 1200 1200 1200 ",b"1200 1200 1200 1200 1200 1200 1200 1200\n")
 pdf=b"%PDF-1.7\n%\xe2\xe3\xcf\xd3\n";offsets=[]
 for i,o in enumerate(objects,1):offsets.append(len(pdf));pdf+=f"{i} 0 obj\n".encode()+o+b"\nendobj\n"
 xref=len(pdf);pdf+=f"xref\n0 {len(objects)+1}\n0000000000 65535 f \n".encode()+b"".join(f"{i:010d} 00000 n \n".encode() for i in offsets)+f"trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
 regions=[]
 def reg(n,r,black):regions.append(dict(name=n,rect=r,rgb=[0,0,0] if black else [255,255,255]))
 samples=[("bar",[1,1,2,18],None),("bit1",[7,2,2,4],1),("bit2",[13,2,2,4],2),("bit4",[7,14,2,4],4),("blank",[13,14,2,4],0),("gap",[21,1,2,18],0)]
 for panel,base in enumerate(bases):
  for k,c in enumerate(codes):
   for name,(xx,yy,w,h),bit in samples:reg(f"p{panel}-g{k}-{name}",[base+24*k+xx,y+yy,w,h],True if bit is None else bool(patterns[c]&bit))
  reg(f"p{panel}-above",[base,y+24,192,4],False);reg(f"p{panel}-below",[base,y-8,192,4],False);reg(f"p{panel}-before",[base-4,y,2,20],False);reg(f"p{panel}-after",[base+194,y,4,20],False)
 reg("orientation",[22,113,12,2],True);reg("bottom-white",[0,0,W,12],False)
 bad={"short-escapes-dropped":[90,90,65,50,66,55],"greedy-fourth-octal-digit":[7,90,33,90,10,23],"decimal-three-digit-escape":[7,90,33,90,101,50,102,55]}
 def pixel(x,yy,mode="correct"):
  if 20<=x<36 and 112<=yy<116:return [0,0,0]
  for panel,base in enumerate(bases):
   seq=bad[mode] if panel==0 and mode in bad else codes
   for k,c in enumerate(seq):
    for rx,ry,rw,rh in rects(c):
     if base+24*k+rx<=x<base+24*k+rx+rw and y+ry<=yy<y+ry+rh:return [0,0,0]
  return [255,255,255]
 models={}
 for n in bad:
  wrong=sum(pixel(xx+.5,yy+.5,n)!=r['rgb'] for r in regions for yy in range(r['rect'][1],r['rect'][1]+r['rect'][3]) for xx in range(r['rect'][0],r['rect'][0]+r['rect'][2]))
  assert wrong>0;models[n]=dict(wrong72=wrong,wrong144=wrong*4)
 visits=sum(r['rect'][2]*r['rect'][3] for r in regions)
 oracle=(json.dumps(dict(schema_version=1,id=slug,width=W,height=HT,coordinates="PDF bottom-left; half-open integer guards",dpis=[72,144],background=[255,255,255,255],regions=regions,models=models,scope="Legal one/two/three-digit octal literal escapes reach eight glyphs exactly, with three-digit escapes followed by digit2/7; hex and independent flat controls."),indent=2)+"\n").encode()
 cs=(P/'author-template.cs.txt').read_text()
 for k,v in {"@@PDF@@":base64.b64encode(pdf).decode(),"@@ORACLE@@":base64.b64encode(oracle).decode(),"@@PDF_HASH@@":H(pdf),"@@ORACLE_HASH@@":H(oracle),"@@VISITS@@":str(visits)}.items():cs=cs.replace(k,v)
 model=dict(status="Frozen analytic model, not render proof",objects=len(objects),streams=8,xref_offsets=offsets,startxref=xref,literal_token_ascii=literal.decode(),literal_token_hex=literal.hex(),expected_codes=codes,expected_hex=expected.hex(),origins=[bases[0]+24*k for k in range(8)],font_size=20,font_matrix=[.001,0,0,.001,0,0],advance=24,glyph_shapes={str(c):rects(c) for c in patterns},panel_bases=bases,y=y,guards=len(regions),visits72=visits,visits144=visits*4,models=models,wrong_model_sequences=bad)
 manifest=dict(schema_version=1,batch="ISO-LITERAL-OCTAL-DIGIT-BOUNDARIES-01",status="Frozen before captures; qualification receipt records measured results",cases=[dict(id=slug,file="original.pdf",sha256=H(pdf),page=0,page_count=1,dpis=[72,144],width=W,height=HT,user_unit=1,license="MIT",contract="Octal escapes with one/two/three digits yield075a215a41324237. Three-digit escapes retain following digit2/7. Hex and flat controls match.",scope="Octal-escape boundary raster integration only; no new lexer arithmetic, font metric, generic literal, continuation, EOL or upstream visual credit")])
 return {"original.pdf":pdf,"oracle.json":oracle,"LiteralOctalDigitBoundaryTests.cs":cs.encode(),"manifest.json":(json.dumps(manifest,indent=2)+"\n").encode(),"model-proof.json":(json.dumps(model,indent=2)+"\n").encode()}
def main():
 out=build();f=P/'public-input-hashes.json';meta={n:dict(bytes=len(b),sha256=H(b)) for n,b in out.items()}
 if f.exists():
  old=json.loads(f.read_text())['files']
  for n,m in meta.items():assert old[n]==m,n
 for n,b in out.items():(P/n).write_bytes(b)
 if not f.exists():f.write_text(json.dumps(dict(schema_version=1,status="Original frozen before capture",files=meta),indent=2)+"\n")
 print(json.dumps(dict(outputs=len(out),frozen=True,files=meta)))
if __name__=="__main__":main()
