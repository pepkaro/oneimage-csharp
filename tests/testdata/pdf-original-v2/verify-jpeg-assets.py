# SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib,json
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def score(im,oracle,dpi):
 s=dpi//72;w,h=oracle["page"];assert im.size==(w*s,h*s)
 pix=im.convert("RGBA").load();wrong=visits=0;fails=[]
 for name,l,b,r,t,g in oracle["regions"]:
  n=0
  for y in range(b*s,t*s):
   for x in range(l*s,r*s):
    visits+=1
    if pix[x,h*s-1-y]!=(g,g,g,255):wrong+=1;n+=1
  if n:fails.append({"region":name,"wrong":n})
 return {"wrong":wrong,"visits":visits,"failures":fails}
def control(oracle,dpi,case,model):
 s=dpi//72;w,h=oracle["page"];im=Image.new("RGB",(w*s,h*s),"white");draw=ImageDraw.Draw(im)
 def paint(l,b,r,t,col):draw.rectangle((l*s,h*s-t*s,r*s-1,h*s-b*s-1),fill=col)
 if case==49:
  for x in [8,56,104]:
   paint(x,44,x+20,64,"black");paint(x+20,24,x+40,44,"black")
  paint(152,24,192,64,"black")
  if model=="omitted-mask":paint(8,24,48,64,"black")
 else:
  for x in [8,56,104,152]:paint(x,32,x+40,72,"black")
  if model=="dictionary-first":paint(8,32,48,72,(0,135,0))
  if model=="omitted-image":paint(8,32,48,72,"white")
 paint(8,8,16,16,"black")
 return im
def main():
 repo=ROOT.parents[2]
 manifest=json.loads((ROOT/"jpeg-review-manifest.json").read_text())
 count=visits=0
 for c in manifest["cases"]:
  folder=repo/c["folder"]
  assert sha(repo/c["source"])==c["sourceSha256"]
  assert sha(folder/"fixture.pdf")==c["pdfSha256"] and sha(folder/"oracle.json")==c["oracleSha256"]
  o=json.loads((folder/"oracle.json").read_text())
  for item in c["expected"]:
   dpi=item["dpi"];f=repo/item["path"];assert sha(f)==item["sha256"]
   with Image.open(f) as im:r=score(im,o,dpi)
   assert r["wrong"]==0 and r["visits"]==o["sample_counts"][dpi==144]
   count+=1;visits+=r["visits"]
 print(json.dumps({"images":count,"probeVisits":visits,"wrong":0,"renders":0,"productInvocations":0}))
 assert count==4 and visits==46970
if __name__=="__main__":main()
