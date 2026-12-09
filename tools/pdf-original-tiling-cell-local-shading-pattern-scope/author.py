# SPDX-License-Identifier: MIT
from pathlib import Path
import json,hashlib,base64
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
slug="tiling-cell-local-shading-pattern-scope"
def build():
 W,HT=656,128;bases=[16+80*i for i in range(8)];Y=32
 colors=[[0,255,0],[255,0,0],[0,0,255],[255,0,0],[0,255,0],[255,0,0],[0,0,255],[0,255,0]]
 names=["Sh0","OuterA","OuterB","OuterA","Sh0"]
 lines=[]
 for x,name in zip(bases,names):lines.append(f"/Pattern cs /{name} scn {x} 32 64 64 re f")
 for x,color in zip(bases[5:],colors[5:]):lines.append("/DeviceRGB cs "+" ".join(str(v//255) for v in color)+f" sc {x} 32 64 64 re f")
 lines.append("/DeviceGray cs 0 sc 16 112 24 8 re f");content=("\n".join(lines)+"\n").encode()
 cell=b"/Pattern cs /Sh0 scn 0 0 16 16 re f\n"
 def stream(b,extra=""):return f"<< {extra} /Length {len(b)} >>\nstream\n".encode()+b+b"endstream"
 def outer(inner):return stream(cell,f"/Type /Pattern /PatternType 1 /PaintType 1 /TilingType 1 /BBox [0 0 16 16] /XStep 16 /YStep 16 /Matrix [1 0 0 1 0 0] /Resources << /Pattern << /Sh0 {inner} 0 R >> >>")
 def inner(shade):return f"<< /Type /Pattern /PatternType 2 /Shading {shade} 0 R /Matrix [1 0 0 1 0 0] >>".encode()
 def shade(c):
  vals=" ".join(str(v//255) for v in c)
  return f"<< /ShadingType 2 /ColorSpace /DeviceRGB /Coords [0 0 16 0] /Domain [0 1] /Extend [true true] /Function << /FunctionType 2 /Domain [0 1] /C0 [{vals}] /C1 [{vals}] /N 1 >> >>".encode()
 objects=[b"<< /Type /Catalog /Pages 2 0 R >>",b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>",b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 656 128] /CropBox [0 0 656 128] /Resources << /Pattern << /Sh0 7 0 R /OuterA 5 0 R /OuterB 6 0 R >> >> /Contents 4 0 R >>",stream(content),outer(8),outer(9),inner(12),inner(10),inner(11),shade([255,0,0]),shade([0,0,255]),shade([0,255,0])]
 pdf=b"%PDF-1.7\n";offsets=[]
 for i,obj in enumerate(objects,1):offsets.append(len(pdf));pdf+=f"{i} 0 obj\n".encode()+obj+b"\nendobj\n"
 xref=len(pdf);pdf+=b"xref\n0 13\n0000000000 65535 f \n"+b"".join(f"{i:010d} 00000 n \n".encode() for i in offsets)+b"trailer\n<< /Size 13 /Root 1 0 R >>\nstartxref\n"+str(xref).encode()+b"\n%%EOF\n"
 regions=[]
 for i,(base,color) in enumerate(zip(bases,colors)):regions.append(dict(name=f"panel{i}",rect=[base+4,36,56,56],rgb=color))
 for i,base in enumerate(bases[:-1]):regions.append(dict(name=f"gap{i}",rect=[base+68,36,8,56],rgb=[255,255,255]))
 regions.extend([dict(name="bottom-white",rect=[0,0,656,16],rgb=[255,255,255]),dict(name="below",rect=[12,24,632,4],rgb=[255,255,255]),dict(name="above",rect=[12,100,632,4],rgb=[255,255,255]),dict(name="orientation",rect=[20,114,16,4],rgb=[0,0,0])])
 models={"page_binding_used_in_cells":{1:[0,255,0],2:[0,255,0],3:[0,255,0]},"first_cell_binding_reused":{2:[255,0,0]},"last_cell_binding_leaks_to_A_repeat":{3:[0,0,255]}}
 wrong={}
 for name,overrides in models.items():
  n=sum(r['rect'][2]*r['rect'][3] for i,r in enumerate(regions[:8]) if i in overrides and r['rgb']!=overrides[i])
  assert n>0;wrong[name]=dict(panel_overrides=overrides,wrong72=n,wrong144=n*4)
 visits=sum(r['rect'][2]*r['rect'][3] for r in regions)
 oracle=(json.dumps(dict(schema_version=1,id=slug,width=W,height=HT,coordinates="PDF bottom-left; half-open integer guard rectangles",dpis=[72,144],background=[255,255,255,255],regions=regions,models=wrong,scope="Pattern-local nested Sh0 resolves independently in two complete colored tiling resource dictionaries; page-before/A-B-A/page-after plus flat controls."),indent=2)+"\n").encode()
 cs=(P/'author-template.cs.txt').read_text()
 for k,v in {"@@PDF@@":base64.b64encode(pdf).decode(),"@@ORACLE@@":base64.b64encode(oracle).decode(),"@@PDF_HASH@@":H(pdf),"@@ORACLE_HASH@@":H(oracle),"@@VISITS@@":str(visits)}.items():cs=cs.replace(k,v)
 manifest=dict(schema_version=1,batch="ISO-TILING-CELL-LOCAL-SHADING-PATTERN-SCOPE-01",status="frozen before captures; qualification receipt records later measurements",cases=[dict(id=slug,file="original.pdf",sha256=H(pdf),page=0,page_count=1,dpis=[72,144],width=W,height=HT,user_unit=1,license="MIT",contract="Identical outer tiling streams select Sh0 from distinct complete local Pattern dictionaries. Page green, A red, B blue, A red, page green and independent flat controls.",scope="Pattern-owned resource-name raster isolation only; narrow documented issue6737 association, not radial geometry or full-row credit")])
 model=dict(status="independent analytic control, not native render",objects=12,streams=3,xref_offsets=offsets,startxref=xref,stream_lengths=[len(content),len(cell),len(cell)],outer_body_sha256=H(cell),outer_bodies_identical=True,outer_pattern_objects=[5,6],inner_pattern_objects=dict(page=7,A=8,B=9),shade_objects=dict(A=10,B=11,page=12),panel_bases=bases,panel_colors=colors,guards=len(regions),visits72=visits,visits144=visits*4,models=wrong)
 return {"original.pdf":pdf,"oracle.json":oracle,"TilingPatternLocalShadingScopeTests.cs":cs.encode(),"manifest.json":(json.dumps(manifest,indent=2)+"\n").encode(),"model-proof.json":(json.dumps(model,indent=2)+"\n").encode()}
def main():
 outputs=build();freeze=P/"public-input-hashes.json";meta={n:dict(bytes=len(b),sha256=H(b)) for n,b in outputs.items()}
 if freeze.exists():
  expected=json.loads(freeze.read_text())["files"]
  for n,m in meta.items():assert m==expected[n],n
 for n,b in outputs.items():(P/n).write_bytes(b)
 if not freeze.exists():freeze.write_text(json.dumps(dict(schema_version=1,status="Frozen original before captures",files=meta),indent=2)+"\n")
 print(json.dumps(dict(outputs=len(outputs),all_frozen_hashes_match=True,files=meta)))
if __name__=="__main__":main()
