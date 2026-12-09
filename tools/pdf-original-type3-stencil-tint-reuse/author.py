# SPDX-License-Identifier: MIT
from pathlib import Path
import json,hashlib,base64
P=Path(__file__).resolve().parent;H=lambda b:hashlib.sha256(b).hexdigest()
slug="type3-stencil-tint-reuse"
def build():
 W,HT=400,160;bases=[16,144,272];y=72;colors=[[255,0,0],[0,0,255],[255,0,0]]
 lines=[b"BT /F 32 Tf 8 Tc 0 Tw 100 Tz 0 Ts 0 Tr 1 0 0 1 16 72 Tm"]
 for c in colors:lines.append((" ".join(str(v//255) for v in c)+" rg (A) Tj").encode())
 lines.append(b"ET")
 for k,c in enumerate(colors):
  rgb=" ".join(str(v//255) for v in c)
  lines.append(f"{rgb} rg q 32 0 0 32 {144+40*k} 72 cm /DirectMask Do Q".encode())
  x=272+40*k;lines.append(f"{rgb} rg {x} 88 16 16 re f {x+16} 72 16 16 re f".encode())
 lines.append(b"0 g 16 144 24 8 re f");content=b"\n".join(lines)+b"\n"
 glyph=b"1000 0 0 0 1000 1000 d1\nq 1000 0 0 1000 0 0 cm /Stencil Do Q\n";mask=bytes([0x40,0x80])
 def stream(b,extra=""):return f"<< {extra} /Length {len(b)} >>\nstream\n".encode()+b+b"\nendstream"
 objects=[b"<< /Type /Catalog /Pages 2 0 R >>",b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>",b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 400 160] /CropBox [0 0 400 160] /Resources << /Font << /F 5 0 R >> /XObject << /DirectMask 7 0 R >> >> /Contents 4 0 R >>",stream(content),b"<< /Type /Font /Subtype /Type3 /FontBBox [0 0 1000 1000] /FontMatrix [.001 0 0 .001 0 0] /CharProcs << /stencilGlyph 6 0 R >> /Encoding << /Type /Encoding /Differences [65 /stencilGlyph] >> /FirstChar 65 /LastChar 65 /Widths [1000] /Resources << /XObject << /Stencil 7 0 R >> >> >>",stream(glyph),stream(mask,"/Type /XObject /Subtype /Image /Width 2 /Height 2 /ImageMask true /BitsPerComponent 1 /Decode [0 1] /Interpolate false")]
 objects=[obj.replace(b" /",b"\n/") if b"stream\n" not in obj else obj for obj in objects]
 pdf=b"%PDF-1.7\n%\xe2\xe3\xcf\xd3\n";offsets=[]
 for i,obj in enumerate(objects,1):offsets.append(len(pdf));pdf+=f"{i} 0 obj\n".encode()+obj+b"\nendobj\n"
 xref=len(pdf);pdf+=b"xref\n0 8\n0000000000 65535 f \n"+b"".join(f"{i:010d} 00000 n \n".encode() for i in offsets)+b"trailer\n<< /Size 8 /Root 1 0 R >>\nstartxref\n"+str(xref).encode()+b"\n%%EOF\n"
 regions=[]
 def reg(n,r,c):regions.append(dict(name=n,rect=r,rgb=c))
 for panel,base in enumerate(bases):
  for k,c in enumerate(colors):
   x=base+40*k
   for name,dx,dy,ink in [('TL',4,20,True),('BR',20,4,True),('TR',20,20,False),('BL',4,4,False)]:reg(f"p{panel}-g{k}-{name}",[x+dx,y+dy,8,8],c if ink else [255,255,255])
   if k<2:reg(f"p{panel}-gap{k}",[x+34,y+2,4,28],[255,255,255])
  reg(f"p{panel}-above",[base,108,112,4],[255,255,255]);reg(f"p{panel}-below",[base,64,112,4],[255,255,255]);reg(f"p{panel}-no-extra",[base+114,72,4,32],[255,255,255])
 reg("orientation",[20,146,16,4],[0,0,0]);reg("bottom-white",[0,0,400,16],[255,255,255])
 def pixel(x,yy,mode="correct"):
  if 16<=x<40 and 144<=yy<152:return [0,0,0]
  for panel,base in enumerate(bases):
   for k,c in enumerate(colors):
    xx=base+40*k
    if xx<=x<xx+32 and y<=yy<y+32:
     ink=(x<xx+16 and yy>=y+16) or (x>=xx+16 and yy<y+16)
     if panel==0 and mode=="inverted-glyph-mask":ink=not ink
     if panel==0 and mode=="opaque-glyph-mask":ink=True
     if ink:return colors[0] if panel==0 and mode=="first-tint-cached" else c
  return [255,255,255]
 models={}
 for n in ["first-tint-cached","inverted-glyph-mask","opaque-glyph-mask"]:
  wrong=sum(pixel(x+.5,yy+.5,n)!=r['rgb'] for r in regions for yy in range(r['rect'][1],r['rect'][1]+r['rect'][3]) for x in range(r['rect'][0],r['rect'][0]+r['rect'][2]))
  assert wrong>0;models[n]=dict(wrong72=wrong,wrong144=wrong*4)
 visits=sum(r['rect'][2]*r['rect'][3] for r in regions)
 oracle=(json.dumps(dict(schema_version=1,id=slug,width=W,height=HT,coordinates="PDF bottom-left; half-open integer guard rectangles",dpis=[72,144],background=[255,255,255,255],regions=regions,models=models,scope="One uncolored Type3 d1 glyph's font-owned stencil is red,blue,red on successive Tj invocations; direct-mask and independent flat controls."),indent=2)+"\n").encode()
 cs=(P/'author-template.cs.txt').read_text()
 for k,v in {"@@PDF@@":base64.b64encode(pdf).decode(),"@@ORACLE@@":base64.b64encode(oracle).decode(),"@@PDF_HASH@@":H(pdf),"@@ORACLE_HASH@@":H(oracle),"@@VISITS@@":str(visits)}.items():cs=cs.replace(k,v)
 manifest=dict(schema_version=1,batch="ISO-TYPE3-STENCIL-TINT-REUSE-01",status="Frozen before captures; later qualification receipt records actual results",cases=[dict(id=slug,file="original.pdf",sha256=H(pdf),page=0,page_count=1,dpis=[72,144],width=W,height=HT,user_unit=1,license="MIT",contract="A single d1 glyph and font-owned2x2 stencil recolor red-blue-red at each Tj, matching direct mask and flat controls.",scope="Type3 stencil tint reuse only; no generic d1, image-mask decode, row-padding, resource-scope, font metric or upstream visual re-credit")])
 model=dict(status="Independent analytic model, not native render",objects=7,streams=3,xref_offsets=offsets,startxref=xref,stream_lengths=[len(content),len(glyph),len(mask)],panel_bases=bases,y=y,glyph_size=32,advance=40,colors=colors,mask_hex=mask.hex(),mask_sha256=H(mask),mask_rows=[[0,1],[1,0]],painted_bit=0,visible_quadrants=["top-left","bottom-right"],glyph_d1=[1000,0,0,0,1000,1000],font_matrix=[.001,0,0,.001,0,0],glyph_stencil_resource_owner="Font/Resources",guards=len(regions),visits72=visits,visits144=visits*4,models=models)
 return {"original.pdf":pdf,"oracle.json":oracle,"Type3StencilTintReuseTests.cs":cs.encode(),"manifest.json":(json.dumps(manifest,indent=2)+"\n").encode(),"model-proof.json":(json.dumps(model,indent=2)+"\n").encode()}
def main():
 outputs=build();freeze=P/'public-input-hashes.json';meta={n:dict(bytes=len(b),sha256=H(b)) for n,b in outputs.items()}
 if freeze.exists():
  expected=json.loads(freeze.read_text())['files']
  for n,m in meta.items():assert m==expected[n],n
 for n,b in outputs.items():(P/n).write_bytes(b)
 if not freeze.exists():freeze.write_text(json.dumps(dict(schema_version=1,status="Original frozen before captures",files=meta),indent=2)+"\n")
 print(json.dumps(dict(outputs=len(outputs),all_frozen_hashes_match=True,files=meta)))
if __name__=="__main__":main()
