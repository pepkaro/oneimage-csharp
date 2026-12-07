# SPDX-License-Identifier: MIT
from pathlib import Path
import json,hashlib
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def score(im,o,dpi):
 s=dpi//72;assert im.size==(240*s,112*s);pix=im.convert('RGBA').load();wrong=visits=0;fails=[]
 for name,l,b,w,h,g in o['regions']:
  n=0
  for y in range(b*s,(b+h)*s):
   for x in range(l*s,(l+w)*s):
    visits+=1
    if pix[x,112*s-1-y]!=(g,g,g,255):wrong+=1;n+=1
  if n:fails.append({'id':name,'wrong':n})
 assert visits==3760*s*s
 return dict(visits=visits,wrong=wrong,failures=fails)
def synthetic(dpi,model):
 s=dpi//72;im=Image.new('RGB',(240*s,112*s),'white');d=ImageDraw.Draw(im)
 def rect(l,b,r,t,g=0):d.rectangle((l*s,(112-t)*s,r*s-1,(112-b)*s-1),fill=(g,g,g))
 for x in [12,84,156]:rect(x+8,44,x+48,76);rect(x+18,12,x+30,20)
 if model=='ignore-group-bbox':rect(4,24,76,96)
 if model=='group-clip-leaks':rect(30,12,42,20,255)
 if model=='omit-group':rect(20,44,60,76,255)
 return im
def main():
 prior=json.loads((ROOT/'receipt.json').read_text());o=json.loads((ROOT/'inputs/oracle.json').read_text());assert len(o['regions'])==19
 assert sha(ROOT/'inputs/original.pdf')==prior['freeze']['pdf_sha256'];assert sha(ROOT/'inputs/oracle.json')==prior['freeze']['oracle_sha256']
 records=json.loads((ROOT/'reference-renders.json').read_text())['records'];assert len(records)==6
 rows=[];controls=[]
 for dpi in [72,144]:
  s=dpi//72;found=[r for r in records if r['dpi']==dpi];assert len(found)==3 and {r['engine'] for r in found}=={'pdfium','pdfjs','mupdf'}
  for r in found:
   p=ROOT/r['output'];assert sha(p)==r['sha256']
   with Image.open(p) as im:result=score(im,o,dpi);rgb=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
   old=next(x for x in prior['references'] if x['dpi']==dpi and x['engine']==r['engine'])
   rows.append(dict(dpi=dpi,engine=r['engine'],image=r['output'],sha256=r['sha256'],rgb_sha256=rgb,historicalPngEqual=r['sha256']==old['png_sha256'],**result))
  for model,n in {'flat':0,'ignore-group-bbox':352*s*s,'group-clip-leaks':32*s*s,'omit-group':560*s*s}.items():
   result=score(synthetic(dpi,model),o,dpi);assert result['wrong']==n;controls.append(dict(model=model,dpi=dpi,expectedWrong=n,**result))
 out={'id':prior['case'],'scope':'Fresh qualification of exact recovered case51 opaque isolated transparency-group bounds; not fractional alpha or soft-mask holds','referenceCaptures':6,'uniquePdfInputs':1,'rows':rows,'controlChecks':controls,'probeVisits':sum(x['visits'] for x in rows),'wrong':sum(x['wrong'] for x in rows),'newFixtureOrCoverageCredit':0}
 (ROOT/'fresh-reference-verification.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:out[k] for k in ['referenceCaptures','probeVisits','wrong']}));assert out['wrong']==0
if __name__=='__main__':main()
