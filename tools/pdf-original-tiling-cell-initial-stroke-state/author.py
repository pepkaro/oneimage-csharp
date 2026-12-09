# SPDX-License-Identifier: MIT
from pathlib import Path
import json,hashlib,base64
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
slug="tiling-cell-initial-stroke-state"
def build():
 W,HT=256,192
 rows=[(16,6,[2,2],1),(104,3,[3,1],2)]
 bases=[8,88,168]
 lines=[]
 patterns=[]
 for ri,(by,width,dash,phase) in enumerate(rows):
  lines.append(f"{width} w [{' '.join(map(str,dash))}] {phase} d")
  for ci,bx in enumerate(bases):
   if ci<2:
    name=f"P{ri}{ci}"
    cell=("1 w [] 0 d\n" if ci==1 else "")+"0 G 2 10 m 18 10 l S\n"
    patterns.append((name,bx,by,cell.encode()))
    lines.append(f"/Pattern cs /{name} scn {bx+8} {by+8} 64 64 re f")
   else:lines.append(f"0 g {bx+8} {by+38} 64 4 re f")
 lines.append("0 g 12 180 20 6 re f")
 content=("\n".join(lines)+"\n").encode()
 def stream(b,extra=""):return f"<< {extra} /Length {len(b)} >>\nstream\n".encode()+b+b"endstream"
 refs=" ".join(f"/{v[0]} {5+i} 0 R" for i,v in enumerate(patterns))
 objects=[b"<< /Type /Catalog /Pages 2 0 R >>",b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>",f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {W} {HT}] /CropBox [0 0 {W} {HT}] /Resources << /Pattern << {refs} >> >> /Contents 4 0 R >>".encode(),stream(content)]
 for name,bx,by,cell in patterns:
  objects.append(stream(cell,f"/Type /Pattern /PatternType 1 /PaintType 1 /TilingType 1 /BBox [0 0 20 20] /XStep 20 /YStep 20 /Matrix [4 0 0 4 {bx} {by}] /Resources << >>"))
 pdf=b"%PDF-1.7\n";offsets=[]
 for i,obj in enumerate(objects,1):offsets.append(len(pdf));pdf+=f"{i} 0 obj\n".encode()+obj+b"\nendobj\n"
 xref=len(pdf);count=len(objects)+1
 pdf+=f"xref\n0 {count}\n0000000000 65535 f \n".encode()+b"".join(f"{i:010d} 00000 n \n".encode() for i in offsets)+f"trailer\n<< /Size {count} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
 regions=[]
 def reg(n,r,c):regions.append(dict(name=n,rect=r,rgb=c))
 for ri,(by,width,dash,phase) in enumerate(rows):
  for ci,bx in enumerate(bases):
   for k in range(14):reg(f"r{ri}-p{ci}-solid{k}",[bx+12+k*4,by+39,2,2],[0,0,0])
   for n,dy in [("below",28),("above",48)]:
    reg(f"r{ri}-p{ci}-{n}",[bx+12,by+dy,56,4],[255,255,255])
   for n,dx in [("left",2),("right",74)]:reg(f"r{ri}-p{ci}-{n}",[bx+dx,by+36,4,8],[255,255,255])
 reg("bottom-white",[0,0,256,8],[255,255,255])
 reg("row-gap",[0,96,256,4],[255,255,255])
 reg("orientation",[16,182,12,2],[0,0,0])
 reg("top-right-white",[224,180,24,8],[255,255,255])
 def pixel(x,y,model="correct"):
  if 12<=x<32 and 180<=y<186:return [0,0,0]
  for ri,(by,width,dash,phase) in enumerate(rows):
   for ci,bx in enumerate(bases):
    use_width=width if model in ("inherited-width","inherited-width-and-dash") and ci==0 else 1
    if bx+8<=x<bx+72 and by+40-2*use_width<=y<by+40+2*use_width:
     if model in ("inherited-dash","inherited-width-and-dash") and ci==0:
      pos=((x-(bx+8))/4+phase)%sum(dash)
      if pos>=dash[0]:return [255,255,255]
     return [0,0,0]
  return [255,255,255]
 models={}
 for n in ["inherited-width","inherited-dash","inherited-width-and-dash"]:
  wrong=sum(pixel(x+.5,y+.5,n)!=r['rgb'] for r in regions for y in range(r['rect'][1],r['rect'][1]+r['rect'][3]) for x in range(r['rect'][0],r['rect'][0]+r['rect'][2]))
  assert wrong>0;models[n]=dict(wrong72=wrong,wrong144=4*wrong)
 visits=sum(r['rect'][2]*r['rect'][3] for r in regions)
 oracle=(json.dumps(dict(schema_version=1,id=slug,width=W,height=HT,coordinates="PDF bottom-left; half-open integer guard rectangles",dpis=[72,144],background=[255,255,255,255],regions=regions,models=models,scope="Page initial solid one-unit stroke state inside colored tiling cells, independent of later caller width/dash; explicit-cell and flat controls."),indent=2)+"\n").encode()
 cs=(P/'author-template.cs.txt').read_text()
 for k,v in {"@@PDF@@":base64.b64encode(pdf).decode(),"@@ORACLE@@":base64.b64encode(oracle).decode(),"@@PDF_HASH@@":H(pdf),"@@ORACLE_HASH@@":H(oracle),"@@VISITS@@":str(visits)}.items():cs=cs.replace(k,v)
 manifest=dict(schema_version=1,batch="ISO-TILING-CELL-INITIAL-STROKE-01",status="Frozen before captures; qualification receipt records later results",cases=[dict(id=slug,file="original.pdf",sha256=H(pdf),page=0,page_count=1,dpis=[72,144],width=W,height=HT,user_unit=1,license="MIT",contract="Two page caller width/dash states do not replace page-initial one-unit solid cell strokes; explicit-cell and flat controls.",scope="Only initial line width/dash inside opaque colored tiling cells; narrow row1426 association, no alpha/full-row credit")])
 model=dict(status="Independent analytic model, not native rendering",objects=len(objects),streams=5,xref_offsets=offsets,startxref=xref,stream_lengths=[len(content)]+[len(v[3]) for v in patterns],rows=[dict(y=y,caller_width=w,caller_dash=d,caller_phase=p) for y,w,d,p in rows],panel_bases=bases,pattern_BBox=[0,0,20,20],pattern_steps=[20,20],pattern_scale=4,cell_line=[2,10,18,10],initial_width=1,expected_page_width=4,initial_dash=[],flat_rectangles=[[bases[2]+8,by+38,64,4] for by,*_ in rows],guards=len(regions),visits72=visits,visits144=4*visits,models=models)
 return {"original.pdf":pdf,"oracle.json":oracle,"TilingCellInitialStrokeStateTests.cs":cs.encode(),"manifest.json":(json.dumps(manifest,indent=2)+"\n").encode(),"model-proof.json":(json.dumps(model,indent=2)+"\n").encode()}
def main():
 outputs=build();freeze=P/'public-input-hashes.json';meta={n:dict(bytes=len(b),sha256=H(b)) for n,b in outputs.items()}
 if freeze.exists():
  expected=json.loads(freeze.read_text())['files']
  for n,v in meta.items():assert v==expected[n],n
 for n,b in outputs.items():(P/n).write_bytes(b)
 if not freeze.exists():freeze.write_text(json.dumps(dict(schema_version=1,status="Original frozen before captures",files=meta),indent=2)+"\n")
 print(json.dumps(dict(outputs=len(outputs),all_frozen_hashes_match=True,files=meta)))
if __name__=="__main__":main()
