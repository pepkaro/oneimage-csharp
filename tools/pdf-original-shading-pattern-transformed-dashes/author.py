# SPDX-License-Identifier: MIT
from pathlib import Path
import json,hashlib,base64
P=Path(__file__).resolve().parent;H=lambda b:hashlib.sha256(b).hexdigest()
slug="shading-pattern-transformed-dashes";W,HT=448,128;bases=[16,160,304]
# Independent device-space intervals from [6 4] phase2 over a58-unit horizontal path, scaled x2.
ink=[[8,16],[24,36],[44,56],[64,76],[84,96],[104,116]]
gaps=[[16,24],[36,44],[56,64],[76,84],[96,104],[116,124]]
def build():
 content=b"q\n0 g\n20 112 16 4 re f\n"
 for panel,base in enumerate(bases[:2]):
  content+=f"q\n2 0 0 3 {base} 16 cm\n".encode()
  content+=b"/Pattern CS /P SCN\n" if panel==0 else b"0 G\n"
  content+=b"6 w\n0 J\n[6 4] 2 d\n4 10 m 62 10 l S\n"
  # No q/Q or cm between pattern painting and this bare caller-state marker.
  content+=b"0 G\n[] 0 d\n4 22 m 10 22 l S\nQ\n"
 for lo,hi in ink:content+=f"{bases[2]+lo} 37 {hi-lo} 18 re f\n".encode()
 content+=f"{bases[2]+8} 73 12 18 re f\nQ\n".encode()
 def stream(data):return b"<< /Length "+str(len(data)).encode()+b" >>\nstream\n"+data+b"\nendstream"
 objects=[b"<< /Type /Catalog /Pages 2 0 R >>",b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>",b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 448 128] /CropBox [0 0 448 128] /Resources << /Pattern << /P 5 0 R >> >> /Contents 4 0 R >>",stream(content),b"<< /Type /Pattern /PatternType 2 /Matrix [1 0 0 1 0 0] /Shading 6 0 R >>",b"<< /ShadingType 2 /ColorSpace /DeviceGray /Coords [0 0 256 0] /Domain [0 1] /Extend [true true] /Function << /FunctionType 2 /Domain [0 1] /C0 [0] /C1 [0] /N 1 >> >>"]
 objects=[o.replace(b" /",b"\n/") if b"stream\n" not in o else o for o in objects]
 pdf=b"%PDF-1.7\n%\xe2\xe3\xcf\xd3\n";offsets=[]
 for i,o in enumerate(objects,1):offsets.append(len(pdf));pdf+=f"{i} 0 obj\n".encode()+o+b"\nendobj\n"
 xref=len(pdf);pdf+=b"xref\n0 7\n0000000000 65535 f \n"+b"".join(f"{i:010d} 00000 n \n".encode() for i in offsets)+f"trailer\n<< /Size 7 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
 regions=[]
 def reg(n,r,black):regions.append(dict(name=n,rect=r,rgb=[0,0,0] if black else [255,255,255]))
 for panel,base in enumerate(bases):
  for state,segments in [('on',ink),('off',gaps)]:
   for k,(lo,hi) in enumerate(segments):
    for n,yy,h in [('low',39,4),('center',45,2),('high',49,4)]:reg(f"p{panel}-{state}{k}-{n}",[base+lo+2,yy,hi-lo-4,h],state=='on')
  reg(f"p{panel}-marker",[base+10,75,8,14],True)
  for n,r in [('marker-left',[base+4,75,2,14]),('marker-right',[base+22,75,4,14]),('marker-below',[base+10,69,8,2]),('marker-above',[base+10,93,8,2]),('above',[base,96,128,4]),('below',[base,30,128,3]),('between',[base,60,128,6]),('left-lower',[base,33,4,27]),('left-upper',[base,66,4,28]),('right',[base+130,32,4,62])]:reg(f"p{panel}-{n}",r,False)
 reg("orientation",[22,113,12,2],True);reg("bottom-white",[0,0,W,12],False)
 def pixel(x,y,mode="correct"):
  if 20<=x<36 and 112<=y<116:return [0,0,0]
  for panel,base in enumerate(bases):
   xx=x-base
   marker=[8,73,12,18] if panel or mode!="caller-scale-lost-for-marker" else [4,35,6,6]
   if marker[0]<=xx<marker[0]+marker[2] and marker[1]<=y<marker[1]+marker[3]:return [0,0,0]
   yl,yh=(43,49) if panel==0 and mode=="unscaled-stroke-width" else (37,55)
   if yl<=y<yh and 8<=xx<124:
    on=((xx-8+2)%10)<6 if panel==0 and mode=="unscaled-dash-distance" else any(a<=xx<b for a,b in ink)
    if on:return [0,0,0]
  return [255,255,255]
 models={}
 for n in ["unscaled-stroke-width","unscaled-dash-distance","caller-scale-lost-for-marker"]:
  wrong=sum(pixel(xx+.5,yy+.5,n)!=r['rgb'] for r in regions for yy in range(r['rect'][1],r['rect'][1]+r['rect'][3]) for xx in range(r['rect'][0],r['rect'][0]+r['rect'][2]))
  assert wrong>0;models[n]=dict(wrong72=wrong,wrong144=wrong*4)
 visits=sum(r['rect'][2]*r['rect'][3] for r in regions)
 oracle=(json.dumps(dict(schema_version=1,id=slug,width=W,height=HT,coordinates="PDF bottom-left; half-open integer guard rectangles",dpis=[72,144],background=[255,255,255,255],regions=regions,models=models,scope="Shading-pattern stroke retains caller2x3 width/dash geometry and later bare caller marker; solid stroke and independent flat controls."),indent=2)+"\n").encode()
 cs=(P/'author-template.cs.txt').read_text()
 for k,v in {"@@PDF@@":base64.b64encode(pdf).decode(),"@@ORACLE@@":base64.b64encode(oracle).decode(),"@@PDF_HASH@@":H(pdf),"@@ORACLE_HASH@@":H(oracle),"@@VISITS@@":str(visits)}.items():cs=cs.replace(k,v)
 manifest=dict(schema_version=1,batch="ISO-SHADING-PATTERN-TRANSFORMED-DASHES-01",status="Frozen before captures; later qualification receipt records measured results",cases=[dict(id=slug,file="original.pdf",sha256=H(pdf),page=0,page_count=1,dpis=[72,144],width=W,height=HT,user_unit=1,license="MIT",contract="PatternType2 black stroke retains caller CTM2x3, width6, dash[6 4] phase2; bare marker stays transformed; direct stroke and flat controls match.",scope="Transformed shading-pattern stroke/dash integration only; narrow documented issue13325_reduced relationship, no full-row or generic dash/pattern credit")])
 model=dict(status="Independent analytic model, not native render",objects=6,streams=1,xref_offsets=offsets,startxref=xref,content_length=len(content),panel_bases=bases,caller_matrix=[2,0,0,3,0,16],path_user=[[4,10],[62,10]],line_width_user=6,dash_user=[6,4],phase_user=2,stroke_y_device=[37,55],ink_device=ink,gaps_device=gaps,marker_user=[[4,22],[10,22]],marker_device=[8,73,12,18],bare_marker_without_qQ_or_cm=True,pattern_type=2,pattern_matrix=[1,0,0,1,0,0],shading_constant_black=True,shading_bbox_absent=True,pattern_extgstate_absent=True,guards=len(regions),visits72=visits,visits144=visits*4,models=models)
 return {"original.pdf":pdf,"oracle.json":oracle,"ShadingPatternTransformedDashTests.cs":cs.encode(),"manifest.json":(json.dumps(manifest,indent=2)+"\n").encode(),"model-proof.json":(json.dumps(model,indent=2)+"\n").encode()}
def main():
 out=build();f=P/'public-input-hashes.json';meta={n:dict(bytes=len(b),sha256=H(b)) for n,b in out.items()}
 if f.exists():
  old=json.loads(f.read_text())['files']
  for n,m in meta.items():assert old[n]==m,n
 for n,b in out.items():(P/n).write_bytes(b)
 if not f.exists():f.write_text(json.dumps(dict(schema_version=1,status="Original frozen before capture",files=meta),indent=2)+"\n")
 print(json.dumps(dict(outputs=len(out),frozen=True,files=meta)))
if __name__=="__main__":main()
