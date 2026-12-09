# SPDX-License-Identifier: MIT
from pathlib import Path
import json,hashlib,base64
P=Path(__file__).resolve().parent;H=lambda b:hashlib.sha256(b).hexdigest();slug="alpha-softmask-ignores-bc"
def build():
 W,HT=624,144;bases=[16,136,256,376,496];lines=[]
 for k in range(4):lines.append(f"q 1 0 0 1 {bases[k]} 24 cm /M{k} gs 0 g 0 0 96 96 re f Q".encode())
 lines.append(b"0 g 496 24 32 64 re f");lines.append(b"0 g 20 128 16 4 re f");content=b"\n".join(lines)+b"\n";group=b"0 g 0 0 32 64 re f\n"
 def stream(b,e=''):return f"<< {e} /Length {len(b)} >>\nstream\n".encode()+b+b"\nendstream"
 def state(sub,bc):
  extra="" if bc is None else f"/BC [{bc}]"
  return f"<< /Type /ExtGState /ca 1 /CA 1 /BM /Normal /SMask << /Type /Mask /S /{sub} /G 5 0 R {extra} /TR /Identity >> >>".encode()
 objects=[b"<< /Type /Catalog /Pages 2 0 R >>",b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>",b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 624 144] /CropBox [0 0 624 144] /Resources << /ExtGState << /M0 6 0 R /M1 7 0 R /M2 8 0 R /M3 9 0 R >> >> /Contents 4 0 R >>",stream(content),stream(group,"/Type /XObject /Subtype /Form /FormType 1 /BBox [0 0 64 64] /Matrix [1 0 0 1 0 0] /Group << /S /Transparency /CS /DeviceGray /I true /K false >> /Resources << >>"),state("Alpha",1),state("Alpha",0),state("Alpha",None),state("Luminosity",1)]
 objects=[obj.replace(b" /",b"\n/") if b"stream\n" not in obj else obj for obj in objects]
 pdf=b"%PDF-1.7\n%\xe2\xe3\xcf\xd3\n";offsets=[]
 for i,obj in enumerate(objects,1):offsets.append(len(pdf));pdf+=f"{i} 0 obj\n".encode()+obj+b"\nendobj\n"
 xref=len(pdf);pdf+=b"xref\n0 10\n0000000000 65535 f \n"+b"".join(f"{i:010d} 00000 n \n".encode() for i in offsets)+b"trailer\n<< /Size 10 /Root 1 0 R >>\nstartxref\n"+str(xref).encode()+b"\n%%EOF\n"
 regions=[]
 def reg(n,r,c):regions.append(dict(name=n,rect=r,rgb=[c]*3))
 for panel,base in enumerate(bases):
  for row in range(3):
   for col in range(3):
    opaque=(col==0 and row<2)
    if panel==3:opaque=not opaque
    reg(f"p{panel}-r{row}-c{col}",[base+32*col+8,24+32*row+8,16,16],0 if opaque else 255)
  for n,r in [('left',[base-4,24,2,96]),('right',[base+98,24,2,96]),('above',[base,124,96,2]),('below',[base,18,96,2])]:reg(f"p{panel}-{n}",r,255)
 reg("orientation",[22,129,12,2],0);reg("bottom-white",[0,0,624,12],255)
 def pixel(x,y,mode="correct"):
  if 20<=x<36 and 128<=y<132:return [0]*3
  for panel,base in enumerate(bases):
   if base<=x<base+96 and 24<=y<120:
    xx=x-base;yy=y-24;opaque=xx<32 and yy<64
    if panel==3:opaque=not opaque
    if panel==0 and mode=="alpha-bc-white-as-opaque":opaque=True
    if panel==0 and mode=="alpha-bc-as-luminosity":opaque=not opaque
    if panel==0 and mode=="alpha-bc-fills-exterior" and (xx>=64 or yy>=64):opaque=True
    return [0 if opaque else 255]*3
  return [255]*3
 models={}
 for n in ["alpha-bc-white-as-opaque","alpha-bc-as-luminosity","alpha-bc-fills-exterior"]:
  counts={}
  for s in [1,2]:
   wrong=sum(pixel((xx+.5)/s,(yy+.5)/s,n)!=q['rgb'] for q in regions for yy in range(q['rect'][1]*s,(q['rect'][1]+q['rect'][3])*s) for xx in range(q['rect'][0]*s,(q['rect'][0]+q['rect'][2])*s))
   assert wrong>0;counts["wrong"+str(72*s)]=wrong
  models[n]=counts
 visits=sum(q['rect'][2]*q['rect'][3] for q in regions)
 oracle=(json.dumps(dict(schema_version=1,id=slug,width=W,height=HT,coordinates="PDF bottom-left; half-open integer guard rectangles",dpis=[72,144],background=[255,255,255,255],regions=regions,models=models,scope="Alpha soft-mask BC white/black/absent must agree, with independent flat-alpha and contrasting Luminosity BC white controls. Only BC subtype gating, no generic alpha, transfer, group geometry, image mask or full upstream credit."),indent=2)+"\n").encode()
 cs=(P/'author-template.cs.txt').read_text()
 for k,v in {"@@PDF@@":base64.b64encode(pdf).decode(),"@@ORACLE@@":base64.b64encode(oracle).decode(),"@@PDF_HASH@@":H(pdf),"@@ORACLE_HASH@@":H(oracle),"@@VISITS@@":str(visits)}.items():cs=cs.replace(k,v)
 manifest=dict(schema_version=1,batch="ISO-ALPHA-SOFTMASK-IGNORES-BC-01",status="Frozen before captures; later qualification receipt records actual results",cases=[dict(id=slug,file="original.pdf",sha256=H(pdf),page=0,page_count=1,dpis=[72,144],width=W,height=HT,user_unit=1,license="MIT",contract="BC is consulted only for Luminosity; three Alpha variants match the independently filled region, including empty interior and exterior mask areas.",scope="Alpha BC subtype gating only; no nonidentity transfer, fractional alpha, image-owned mask, clipping or full upstream row credit")])
 model=dict(status="Independent analytic model, not native render",objects=9,streams=2,xref_offsets=offsets,startxref=xref,stream_lengths=[len(content),len(group)],panel_bases=bases,mask_bbox=[0,0,64,64],group_opaque_rect=[0,0,32,64],target_rect=[0,0,96,96],variants=["Alpha-BC1","Alpha-BC0","Alpha-no-BC","Luminosity-BC1","flat-Alpha"],TR="Identity",group_space="DeviceGray",guards=len(regions),visits72=visits,visits144=visits*4,models=models)
 return {"original.pdf":pdf,"oracle.json":oracle,"AlphaSoftMaskBackdropTests.cs":cs.encode(),"manifest.json":(json.dumps(manifest,indent=2)+"\n").encode(),"model-proof.json":(json.dumps(model,indent=2)+"\n").encode()}
def main():
 outputs=build();freeze=P/'public-input-hashes.json';meta={n:dict(bytes=len(b),sha256=H(b)) for n,b in outputs.items()}
 if freeze.exists():
  expected=json.loads(freeze.read_text())['files']
  for n,m in meta.items():assert m==expected[n],n
 for n,b in outputs.items():(P/n).write_bytes(b)
 if not freeze.exists():freeze.write_text(json.dumps(dict(schema_version=1,status="Original frozen before captures",files=meta),indent=2)+"\n")
 print(json.dumps(dict(outputs=len(outputs),all_frozen_hashes_match=True,files=meta)))
if __name__=="__main__":main()
