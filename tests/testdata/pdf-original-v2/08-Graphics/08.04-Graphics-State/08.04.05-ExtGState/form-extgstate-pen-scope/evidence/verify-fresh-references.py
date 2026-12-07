# SPDX-License-Identifier: MIT
from pathlib import Path
import json,hashlib,math
from PIL import Image
ROOT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def wrong_paint(x,y,widths):
 for i,cy in enumerate([180,136,92,48]):
  if ((24<=x<104 and cy-widths[i]/2<=y<cy+widths[i]/2) or (152<=x<232 and cy-[4,16,4,10][i]/2<=y<cy+[4,16,4,10][i]/2)):return 0
 return 0 if 244<=x<250 and 10<=y<16 else 255
def score(image,oracle,dpi,widths=None):
 s=dpi//72;assert image.size==(256*s,224*s)
 pix=image.convert('RGBA').load();visits=wrong=0;fail=[]
 for r in oracle['regions']:
  l,b,w,h=r['rect'];t=b+h
  x0,x1=math.ceil(l*s-.5),math.ceil((l+w)*s-.5);y0,y1=math.ceil((224-t)*s-.5),math.ceil((224-b)*s-.5)
  n=0;v=r['rgb'][0]
  for y in range(y0,y1):
   for x in range(x0,x1):
    got=pix[x,y] if widths is None else (lambda z:(z,z,z,255))(wrong_paint((x+.5)/s,224-(y+.5)/s,widths))
    visits+=1
    if got!=(v,v,v,255):n+=1;wrong+=1
  if n:fail.append({'id':r['id'],'wrong':n})
 assert visits==6096*s*s
 return dict(visits=visits,wrong=wrong,failures=fail)
def main():
 historical=json.loads((ROOT/'receipt.json').read_text());oracle=json.loads((ROOT/'inputs/oracle.json').read_text())
 assert sha(ROOT/'inputs/original.pdf')==historical['hashes']['original.pdf']
 assert sha(ROOT/'inputs/oracle.json')==historical['hashes']['oracle.json']
 records=json.loads((ROOT/'reference-renders.json').read_text())['records'];assert len(records)==6
 rows=[];controls=[]
 for dpi in [72,144]:
  found=[r for r in records if r['dpi']==dpi];assert len(found)==3 and {r['engine'] for r in found}=={'pdfium','pdfjs','mupdf'}
  for r in found:
   p=ROOT/r['output'];assert sha(p)==r['sha256']
   with Image.open(p) as im:
    rgb=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest();v=score(im,oracle,dpi)
   hist=next(x for x in historical['references'] if x['dpi']==dpi and x['engine']==r['engine'])
   rows.append(dict(engine=r['engine'],dpi=dpi,image=r['output'],sha256=r['sha256'],rgb_sha256=rgb,historicalRgbEqual=rgb==hist['rgb_sha256'],**v))
  for name,widths in {'flat':[4,16,4,10],**oracle['wrong_models']}.items():
   v=score(Image.new('RGB',(256*dpi//72,224*dpi//72),'white'),oracle,dpi,widths)
   expected=0 if name=='flat' else 408*(dpi//72)**2
   assert v['wrong']==expected
   controls.append(dict(model=name,dpi=dpi,expectedWrong=expected,**v))
 result={'id':historical['id'],'scope':'Fresh reference qualification of exact byte-recovered historical case53; no new fixture or coverage','views':6,'rows':rows,'controlChecks':controls,'probeVisits':sum(x['visits'] for x in rows),'wrong':sum(x['wrong'] for x in rows),'historicalEvidenceSeparate':True}
 (ROOT/'fresh-reference-verification.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:result[k] for k in ['views','probeVisits','wrong']}));print('controls',len(controls));assert result['wrong']==0
if __name__=='__main__':main()
