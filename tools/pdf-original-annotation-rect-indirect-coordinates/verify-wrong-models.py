# SPDX-License-Identifier: MIT
# Virtual wrong-result substitutions on exact saved captures; no PDF/PNG bytes changed.
from pathlib import Path
from PIL import Image
import json,hashlib
P=Path(__file__).resolve().parent
o=json.loads((P/"oracle.json").read_text())
g=json.loads((P/"reference-grading.json").read_text())
assert g["agreement"],"No wrong-model qualification on a reference hold"
rows=json.loads((P/"reference-renders.json").read_text())["records"]
proof=json.loads((P/"model-proof.json").read_text())["model_comparisons"]
def inside(x,y,r):a,b,w,h=r;return a<=x<a+w and b<=y<b+h
def value(im,x,y,s,mode):
 xx=(x+0.5)/s;yy=(y+0.5)/s
 old=[20,24,56,40]
 new=[24,20,40,56] if mode=="transpose-rect-coordinate-axes" else [8,9,2,2] if mode=="object-numbers-as-coordinates" else [0,0,0,0]
 if inside(xx,yy,old) or inside(xx,yy,new):
  if not inside(xx,yy,new):return (255,255,255,255)
  if mode=="transpose-rect-coordinate-axes" and inside(xx,yy,[24,20,10,14]):return (255,0,0,255)
  return (0,0,255,255)
 return im.getpixel((x,im.height-1-y))
results=[]
for r in rows:
 p=P/r["output"];assert hashlib.sha256(p.read_bytes()).hexdigest()==r["sha256"]
 im=Image.open(p).convert("RGBA");s=r["dpi"]//72
 assert im.size==(268*s,104*s)
 for mode in ["omit-indirect-annotation","object-numbers-as-coordinates","transpose-rect-coordinate-axes"]:
  wrong=visits=0
  for reg in o["regions"]:
   a,b,w,h=reg["rect"]
   for y in range(b*s,(b+h)*s):
    for x in range(a*s,(a+w)*s):
     wrong+=value(im,x,y,s,mode)!=tuple(reg["rgb"]+[255]);visits+=1
  assert wrong>0 and dict(visits=visits,wrong=wrong)==proof[str(r["dpi"])][mode]
  results.append(dict(engine=r["engine"],dpi=r["dpi"],model=mode,wrong=wrong,visits=visits))
out=dict(scope="Captured interior-probe discrimination only; no altered PNG or PDF and no internal-route claim",comparisons=len(results),all_fail=True,results=results)
(P/"captured-wrong-models.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(out,indent=2))
