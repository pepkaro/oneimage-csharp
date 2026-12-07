#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Original PDF corpus contributors
"""Original direct-sh temporary BBox clip restoration, independent flat control."""
from pathlib import Path
import hashlib,json
P=Path(__file__).resolve().parent
ID='ISO-SH-BBOX-RESTORE-01'
def sha(b):return hashlib.sha256(b).hexdigest()
def pdf():
 c=b'''q
16 24 160 112 re W n
0 g 0 G 12 w 0 J
/Sh0 sh
0 32 192 12 re f
0 124 m 192 124 l S
168 0 8 160 re f
Q
q
0 g
256 56 96 48 re f
224 32 160 12 re f
224 118 160 12 re f
376 24 8 112 re f
400 144 6 6 re f
Q
'''
 objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 416 160] /CropBox [0 0 416 160] /Resources << /Shading << /Sh0 5 0 R >> >> /Contents 4 0 R >>',b'<< /Length '+str(len(c)).encode()+b' >>\nstream\n'+c+b'endstream',b'<< /ShadingType 2 /ColorSpace /DeviceRGB /Coords [48 56 144 56] /Extend [true true] /BBox [48 56 144 104] /Function << /FunctionType 2 /Domain [0 1] /C0 [0 0 0] /C1 [0 0 0] /N 1 >> >>']
 out=bytearray(b'%PDF-1.7\n% Original MIT shading BBox restores the prior clip\n');offs=[]
 for i,o in enumerate(objs,1):offs.append(len(out));out.extend(f'{i} 0 obj\n'.encode()+o+b'\nendobj\n')
 start=len(out);out.extend(f'xref\n0 {len(objs)+1}\n0000000000 65535 f \n'.encode())
 for n in offs:out.extend(f'{n:010d} 00000 n \n'.encode())
 out.extend(f'trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode());return bytes(out)
def main():
 b=pdf();(P/'original.pdf').write_bytes(b);regions=[]
 def add(n,r,black):regions.append(dict(id=n,rect=r,rgb=[0,0,0] if black else [255,255,255]))
 for panel,dx in [('subject',0),('flat',208)]:
  probes=[('shading-center',[56,64,80,32],True),('later-fill',[24,34,136,8],True),('later-stroke',[24,120,136,8],True),('later-vertical',[170,26,4,108],True),('old-clip-left-fill',[8,34,4,8],False),('old-clip-right-fill',[184,34,4,8],False),('old-clip-left-stroke',[8,120,4,8],False),('old-clip-right-stroke',[184,120,4,8],False),('old-clip-top',[170,140,4,8],False),('old-clip-bottom',[170,8,4,12],False),('gap-below-shading',[56,48,80,4],False),('gap-above-shading',[56,108,80,4],False),('gap-left-shading',[24,64,16,32],False),('gap-right-shading',[152,64,8,32],False)]
  for n,rgbrect,black in probes:r=rgbrect.copy();r[0]+=dx;add(panel+'/'+n,r,black)
 add('orientation-marker',[401,145,4,4],True);add('paper-corner',[4,4,8,8],False)
 def inside(x,y,rect):a,b,w,h=rect;return a<=x<a+w and b<=y<b+h
 def painted(x,y,mode):
  if inside(x,y,[400,144,6,6]):return True
  if any(inside(x,y,r) for r in [[256,56,96,48],[224,32,160,12],[224,118,160,12],[376,24,8,112]]):return True
  if inside(x,y,[48,56,96,48]):return True
  post=any(inside(x,y,r) for r in [[0,32,192,12],[0,118,192,12],[168,0,8,160]])
  clip=[48,56,96,48] if mode=='permanent-bbox' else [0,0,416,160] if mode=='restore-page-instead-of-old-clip' else [16,24,160,112]
  return post and inside(x,y,clip)
 models={}
 for dpi in [72,144]:
  s=dpi//72;count=sum(r['rect'][2]*r['rect'][3] for r in regions)*s*s;checks={}
  for mode in ['literal','permanent-bbox','restore-page-instead-of-old-clip']:
   wrong=0
   for r in regions:
    x,y,w,h=r['rect'];expected=r['rgb']==[0,0,0]
    for iy in range(y*s,(y+h)*s):
     for ix in range(x*s,(x+w)*s):wrong+=painted((ix+.5)/s,(iy+.5)/s,mode)!=expected
   checks[mode]=wrong
  assert checks['literal']==0 and checks['permanent-bbox']>0 and checks['restore-page-instead-of-old-clip']>0
  models[str(dpi)]=dict(visits=count,wrong=checks)
 o=dict(id=ID,license='MIT',clause='ISO 32000-1:2008 8.7.4.3 Table78 BBox; 8.7.4.2',width=416,height=160,coordinates='PDF points bottom-left',regions=regions,model_checks=models,scope='Shading BBox is temporary: following fill/stroke use the original current clip, neither the shading BBox nor the full page. No alpha, pattern, gradient precision, basic BBox or generic clip credit.')
 ob=(json.dumps(o,indent=2)+'\n').encode();(P/'oracle.json').write_bytes(ob)
 (P/'manifest.json').write_text(json.dumps(dict(cases=[dict(id=ID,file='original.pdf',sha256=sha(b),dpis=[72,144],license='MIT',annotations='none',user_unit=1)]),indent=2)+'\n')
 print(json.dumps(dict(pdf_bytes=len(b),pdf_sha256=sha(b),oracle_sha256=sha(ob),regions=len(regions),model_checks=models),indent=2))
if __name__=='__main__':main()
