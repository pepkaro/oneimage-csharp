#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Original PDF corpus contributors
"""Original B implicit fill closure versus b explicit stroke closure."""
from pathlib import Path
import hashlib,json
P=Path(__file__).resolve().parent
ID='ISO-OPEN-FILL-STROKE-01'
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 c=''
 for dx,op in [(0,'B'),(128,'b')]:c+=f'q 1 0 0 rg 0 G 12 w 0 J 0 j 10 M {24+dx} 24 m {104+dx} 24 l {104+dx} 88 l {24+dx} 88 l {op} Q\n'
 # Independent controls use filled rectangles only, no stroked path or B/b.
 c+='1 0 0 rg 280 24 80 64 re f\n0 g 280 18 86 12 re f 354 18 12 76 re f 280 82 86 12 re f\n'
 c+='0 g 402 18 92 76 re f\n1 0 0 rg 414 30 68 52 re f\n0 g 500 100 6 6 re f\n'
 cb=c.encode();objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 512 112] /CropBox [0 0 512 112] /Resources << >> /Contents 4 0 R >>',b'<< /Length '+str(len(cb)).encode()+b' >>\nstream\n'+cb+b'endstream']
 out=bytearray(b'%PDF-1.7\n% Original MIT open contour fill and stroke closure\n');offs=[]
 for i,o in enumerate(objs,1):offs.append(len(out));out.extend(f'{i} 0 obj\n'.encode()+o+b'\nendobj\n')
 start=len(out);out.extend(f'xref\n0 {len(objs)+1}\n0000000000 65535 f \n'.encode())
 for n in offs:out.extend(f'{n:010d} 00000 n \n'.encode())
 out.extend(f'trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode())
 for i,n in enumerate(offs,1):assert out[n:].startswith(f'{i} 0 obj\n'.encode())
 regions=[]
 for panel,dx,closed in [('B-open',0,False),('b-closed',128,True),('flat-open',256,False),('flat-closed',384,True)]:
  probes=[('fill-center',[40,40,48,32],'red'),('left-fill-seam',[25,40,3,32],'black' if closed else 'red'),('left-outside-seam',[20,40,2,32],'black' if closed else 'white'),('left-far-outside',[12,40,4,32],'white'),('bottom-stroke',[40,20,48,4],'black'),('right-stroke',[100,40,8,32],'black'),('top-stroke',[40,86,48,4],'black'),('bottom-left-corner',[20,20,2,2],'black' if closed else 'white'),('top-left-corner',[20,90,2,2],'black' if closed else 'white'),('outside-bottom',[40,12,48,4],'white'),('outside-top',[40,98,48,4],'white'),('outside-right',[114,40,4,32],'white'),('fill-bottom-interior',[40,32,48,4],'red')]
  for name,r,color in probes:r=r.copy();r[0]+=dx;regions.append(dict(id=panel+'/'+name,rect=r,rgb={'red':[255,0,0],'black':[0,0,0],'white':[255,255,255]}[color]))
 regions.extend([dict(id='orientation-marker',rect=[501,101,4,4],rgb=[0,0,0]),dict(id='paper-corner',rect=[4,4,8,8],rgb=[255,255,255])])
 def inside(x,y,r):a,b,w,h=r;return a<=x<a+w and b<=y<b+h
 def paint(x,y,mode):
  if inside(x,y,[500,100,6,6]):return [0,0,0]
  panel=int(x//128);x-=panel*128;closed=panel in [1,3]
  if mode=='B-stroke-also-closes' and panel==0:closed=True
  if mode=='b-stroke-left-open' and panel==1:closed=False
  color=[255,255,255]
  if inside(x,y,[24,24,80,64]) and not(mode=='B-fill-left-open-and-empty' and panel==0):color=[255,0,0]
  if closed:
   if inside(x,y,[18,18,92,76]) and not inside(x,y,[30,30,68,52]):color=[0,0,0]
  elif any(inside(x,y,r) for r in [[24,18,86,12],[98,18,12,76],[24,82,86,12]]):color=[0,0,0]
  return color
 models={}
 for dpi in [72,144]:
  s=dpi//72;checks={};visits=sum(r['rect'][2]*r['rect'][3] for r in regions)*s*s
  for mode in ['literal','B-stroke-also-closes','b-stroke-left-open','B-fill-left-open-and-empty']:
   wrong=0
   for r in regions:
    x,y,w,h=r['rect']
    for iy in range(y*s,(y+h)*s):
     for ix in range(x*s,(x+w)*s):wrong+=paint((ix+.5)/s,(iy+.5)/s,mode)!=r['rgb']
   checks[mode]=wrong
  assert checks['literal']==0 and all(checks[k]>0 for k in checks if k!='literal')
  models[str(dpi)]=dict(visits=visits,wrong=checks)
 o=dict(id=ID,license='MIT',clause='ISO 32000-1:2008 8.5.3.1 Table60; 8.5.3.2; 8.5.3.3',width=512,height=112,coordinates='PDF points bottom-left',regions=regions,model_checks=models,scope='B implicitly closes for fill without closing the stroked contour; b explicitly closes before fill and stroke. Opaque RGB interiors and independent filled-rectangle controls; no alpha, generic joins/caps or upstream parity claim.')
 ob=(json.dumps(o,indent=2)+'\n').encode();(P/'original.pdf').write_bytes(out);(P/'oracle.json').write_bytes(ob)
 (P/'manifest.json').write_text(json.dumps(dict(cases=[dict(id=ID,file='original.pdf',sha256=sha(out),dpis=[72,144],license='MIT',annotations='none',user_unit=1)]),indent=2)+'\n')
 print(json.dumps(dict(pdf_bytes=len(out),pdf_sha256=sha(out),oracle_sha256=sha(ob),regions=len(regions),model_checks=models),indent=2))
if __name__=='__main__':main()
