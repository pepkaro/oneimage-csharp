# SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib,json
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def score(im,o,dpi,ann):
 s=dpi//72;assert im.size==(240*s,120*s);pix=im.convert('RGBA').load();visits=wrong=pageVisits=pageWrong=0;fail=[]
 for r in o['regions']:
  l,b,w,h=r['rect'];col=(255,255,255,255) if ann=='off' and r['annotation_paint'] else tuple(r['rgb'])+(255,)
  n=0
  for y in range(b*s,(b+h)*s):
   for x in range(l*s,(l+w)*s):
    mismatch=pix[x,120*s-1-y]!=col;visits+=1;wrong+=mismatch;n+=mismatch
    if not r['annotation_paint']:pageVisits+=1;pageWrong+=mismatch
  if n:fail.append({'id':r['id'],'wrong':n})
 assert visits==1712*s*s
 return dict(visits=visits,wrong=wrong,pageControlVisits=pageVisits,pageControlWrong=pageWrong,failures=fail)
def synthetic(dpi,model):
 s=dpi//72;im=Image.new('RGB',(240*s,120*s),'white');d=ImageDraw.Draw(im)
 def rect(l,b,w,h,c):d.rectangle((l*s,(120-b-h)*s,(l+w)*s-1,(120-b)*s-1),fill=c)
 for i,x in enumerate([16,96,176]):
  c=(255,0,0)
  if model=='DA-blue' and i==0:c=(0,0,255)
  if model=='DA-green' and i==1:c=(0,255,0)
  if model=='off' and i<2:c=(255,255,255)
  rect(x,40,16,24,c);rect(x+16,40,32,8,c)
 rect(8,8,8,8,(0,0,255));return im
def main():
 prior=json.loads((ROOT/'receipt.json').read_text());o=json.loads((ROOT/'inputs/oracle.json').read_text())
 assert sha(ROOT/'inputs/original.pdf')==prior['pdf']['sha256'];assert sha(ROOT/'inputs/oracle.json')==prior['oracle']['sha256']
 records=json.loads((ROOT/'reference-renders.json').read_text())['records'];assert len(records)==12
 rows=[];controls=[]
 for dpi in [72,144]:
  s=dpi//72
  checks=[('flat-on','flat','on',0),('DA-blue','DA-blue','on',208*s*s),('DA-green','DA-green','on',208*s*s),('omitted-on','off','on',416*s*s),('flat-off','off','off',0),('unhidden-off','flat','off',416*s*s)]
  for name,model,ann,n in checks:
   result=score(synthetic(dpi,model),o,dpi,ann);assert result['wrong']==n
   controls.append(dict(name=name,dpi=dpi,annotations=ann,expectedWrong=n,**result))
  for ann in ['on','off']:
   found=[r for r in records if r['dpi']==dpi and r['annotations']==ann];assert len(found)==3 and {r['engine'] for r in found}=={'pdfium','pdfjs','mupdf'}
   for r in found:
    p=ROOT/r['output'];assert sha(p)==r['sha256']
    with Image.open(p) as im:result=score(im,o,dpi,ann);rgb=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
    hist=next(x for x in prior['reference_results'] if x['dpi']==dpi and x['annotations']==ann and x['engine']==r['engine'])
    rows.append(dict(dpi=dpi,annotations=ann,engine=r['engine'],image=r['output'],sha256=r['sha256'],rgb_sha256=rgb,historicalPngEqual=r['sha256']==hist['png_sha256'],**result))
 out={'id':prior['case'],'scope':'Fresh exact recovered case52 static explicit appearance views; on/off separately measured; not browser DOM','referenceCaptures':12,'uniquePdfInputs':1,'rows':rows,'controlChecks':controls,'probeVisits':sum(x['visits'] for x in rows),'wrong':sum(x['wrong'] for x in rows),'settingsTotals':{ann:{'views':sum(x['annotations']==ann for x in rows),'visits':sum(x['visits'] for x in rows if x['annotations']==ann),'wrong':sum(x['wrong'] for x in rows if x['annotations']==ann)} for ann in ['on','off']},'newFixtureOrCoverageCredit':0}
 (ROOT/'fresh-reference-verification.json').write_text(json.dumps(out,indent=2)+'\n')
 print(json.dumps({k:out[k] for k in ['referenceCaptures','probeVisits','wrong','settingsTotals']}));assert out['wrong']==0
if __name__=='__main__':main()
