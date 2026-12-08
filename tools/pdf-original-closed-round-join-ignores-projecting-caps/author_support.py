# SPDX-License-Identifier: MIT
from pathlib import Path
import base64,hashlib,json,re
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def dump(name,value): (P/name).write_text(json.dumps(value,indent=2)+"\n")
def stream(data,extra=""):
 if isinstance(data,str):data=data.encode("ascii")
 return f"<< {extra} /Length {len(data)} >>\nstream\n".encode()+data+b"\nendstream"
def pdf(objects,title):
 b=b"%PDF-1.7\n% Original MIT "+title.encode()+b"\n";offset=[0]
 for i,v in enumerate(objects,1):
  offset.append(len(b));b+=f"{i} 0 obj\n".encode()+(v.encode() if isinstance(v,str) else v)+b"\nendobj\n"
 x=len(b);b+=f"xref\n0 {len(offset)}\n0000000000 65535 f \n".encode()
 b+=b"".join(f"{v:010} 00000 n \n".encode() for v in offset[1:])
 b+=f"trailer\n<< /Size {len(offset)} /Root 1 0 R >>\nstartxref\n{x}\n%%EOF\n".encode()
 for i,v in enumerate(offset[1:],1):assert b[v:].startswith(f"{i} 0 obj\n".encode())
 assert b[x:].startswith(b"xref");return b

def model_rgb(model,x,y):
 import math
 rgb=[255,255,255]
 shapes=model if isinstance(model,list) else model['rectangles']
 for item in shapes:
  a,b,w,h=item['rect']
  if a<=x<a+w and b<=y<b+h:rgb=item['rgb']
 if isinstance(model,dict):
  for item in model.get('polygons',[]):
   pts=item['points'];cross=[(pts[(i+1)%len(pts)][0]-a)*(y-b)-(pts[(i+1)%len(pts)][1]-b)*(x-a) for i,(a,b) in enumerate(pts)]
   if all(v>=-1e-12 for v in cross) or all(v<=1e-12 for v in cross):rgb=item['rgb']
 if isinstance(model,dict):
  for item in model.get('circles',[]):
   cx,cy=item['center'];rr=item['radius']
   if (x-cx)**2+(y-cy)**2<=rr**2:rgb=item['rgb']
 if isinstance(model,dict) and 'shade_rect' in model:
  a,b,w,h=model['shade_rect']
  if a<=x<a+w and b<=y<b+h:
   table=model['function_table'];u=(x-a)*(len(table)-1)/w;i=min(len(table)-2,int(u));f=u-i;v=table[i]*(1-f)+table[i+1]*f;rgb=[max(0,min(255,math.floor(255*v+.5)))]*3
 return rgb

def finish(cfg,objects,oracle,models):
 b=pdf(objects,cfg["title"]);(P/"original.pdf").write_bytes(b);dump("oracle.json",oracle);o=(P/"oracle.json").read_bytes()
 visits=sum(r["rect"][2]*r["rect"][3] for r in oracle["regions"])
 s=(P/"author-template.cs.txt").read_text()
 s=s.replace("VerticalCharacterSpacingTests",cfg["class"]).replace("SignedVerticalCharacterSpacingMatchesLiteralPositions",cfg["method"]).replace("vertical-character-spacing",cfg["id"])
 s=s.replace("9.3.2/9.4.4: signed vertical Tc at normal horizontal scale.",cfg["comment"]).replace('[Trait("Section", "9.3.2")]',f'[Trait("Section", "{cfg["section"]}")]')
 for var,data in [("Pdf",b),("Oracle",o)]:
  s=re.sub(r'(private const string '+var+r' = ")[^"]*(";)',lambda m:m[1]+base64.b64encode(data).decode()+m[2],s)
  s=re.sub(r'(Decode\('+var+r', ")[^"]*("\))',lambda m:m[1]+H(data)+m[2],s)
 s=s.replace("1008 * scale",str(oracle["width"])+" * scale").replace("176 * scale",str(oracle["height"])+" * scale").replace("int expectedVisits = 36240;",f"int expectedVisits = {visits};")
 (P/(cfg["class"]+".cs")).write_text(s)
 dump("manifest.json",dict(license="MIT",cases=[dict(id=cfg["id"],file="original.pdf",sha256=H(b),dpis=[72,144],page=0,width=oracle["width"],height=oracle["height"]) ]))
 # Validate every declared control/guard, including panels outside the subject.
 all_model=cfg['all_probe_model'];all_checks=[]
 for dpi in [72,144]:
  scale=dpi//72;all_wrong=all_visits=0
  for r in oracle['regions']:
   x,y,w,h=r['rect']
   for iy in range(y*scale,(y+h)*scale):
    for ix in range(x*scale,(x+w)*scale):
     all_wrong+=model_rgb(all_model,(ix+.5)/scale,(iy+.5)/scale)!=r['rgb'];all_visits+=1
  assert all_wrong==0,('all-probe-control-model',dpi,all_wrong)
  all_checks.append(dict(dpi=dpi,visits=all_visits,wrong=all_wrong))
 dump('all-probe-model-proof.json',dict(frozen_before_capture=True,scope='Independent local paint model covers every declared subject/control/guard region; no full-image claim',model=all_model,records=all_checks))
 # Independent literal rectangle models; only subject panel scored here.
 rows=[]
 for dpi in [72,144]:
  scale=dpi//72;row=dict(dpi=dpi,models={})
  for name,rects in models.items():
   wrong=0
   for r in oracle["regions"]:
    if not r["id"].startswith("subject/"):continue
    x,y,w,h=r["rect"]
    for iy in range(y*scale,(y+h)*scale):
     for ix in range(x*scale,(x+w)*scale):
      px=(ix+.5)/scale;py=(iy+.5)/scale
      rgb=model_rgb(rects,px,py)
      wrong+=(rgb!=r["rgb"])
   row["models"][name]=wrong
  assert row["models"]["literal-correct"]==0
  assert all(n>0 for k,n in row["models"].items() if k!="literal-correct")
  rows.append(row)
 dump("wrong-model-proof.json",dict(frozen_before_capture=True,models=models,subject_probe_pixel_mismatches=rows))
 print(json.dumps(dict(id=cfg["id"],pdf_bytes=len(b),pdf_sha256=H(b),oracle_sha256=H(o),source_sha256=H(s.encode()),regions=len(oracle["regions"]),visits72=visits,wrong_models=rows)))
