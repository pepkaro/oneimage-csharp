#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Original PDF corpus contributors
"""Original direct-sh caller-color preservation fixture, no external assets."""
from pathlib import Path
import json,hashlib
P=Path(__file__).resolve().parent
ID='ISO-SH-COLOR-PRESERVE-01'
def sha(b):return hashlib.sha256(b).hexdigest()
def pdf():
 c=b'''q
1 0 0 rg 0 0 1 RG 12 w 0 J
/Sh0 sh
96 112 48 32 re f
168 128 m 216 128 l S
Q
q
0 0 0 rg 16 32 208 48 re f
1 0 0 rg 96 40 48 32 re f
0 0 1 rg 168 50 48 12 re f
0 0 0 rg 236 160 6 6 re f
Q
'''
 objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 256 176] /CropBox [0 0 256 176] /Resources << /Shading << /Sh0 5 0 R >> >> /Contents 4 0 R >>',b'<< /Length '+str(len(c)).encode()+b' >>\nstream\n'+c+b'endstream',b'<< /ShadingType 2 /ColorSpace /DeviceGray /Coords [16 104 224 104] /Extend [true true] /BBox [16 104 224 152] /Function << /FunctionType 2 /Domain [0 1] /Range [0 1] /C0 [0] /C1 [0] /N 1 >> >>']
 out=bytearray(b'%PDF-1.7\n% Original MIT direct shading preserves caller colors\n');offs=[]
 for i,o in enumerate(objs,1):offs.append(len(out));out.extend(f'{i} 0 obj\n'.encode()+o+b'\nendobj\n')
 start=len(out);out.extend(f'xref\n0 {len(objs)+1}\n0000000000 65535 f \n'.encode())
 for n in offs:out.extend(f'{n:010d} 00000 n \n'.encode())
 out.extend(f'trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode());return bytes(out)
def main():
 b=pdf();(P/'original.pdf').write_bytes(b);regions=[]
 black=[0,0,0];red=[255,0,0];blue=[0,0,255];white=[255,255,255]
 def add(n,rect,rgb):regions.append(dict(id=n,rect=rect,rgb=rgb))
 for row,y in [('subject',104),('flat',32)]:
  add(row+'/shading-or-flat-black',[24,y+8,40,32],black)
  add(row+'/fill-red',[100,y+12,40,24],red)
  add(row+'/stroke-blue',[172,y+20,40,8],blue)
  add(row+'/red-below',[100,y+4,40,2],black);add(row+'/red-above',[100,y+42,40,2],black)
  add(row+'/blue-below',[172,y+8,40,6],black);add(row+'/blue-above',[172,y+34,40,6],black)
  add(row+'/band-right',[218,y+8,4,32],black);add(row+'/band-left',[18,y+8,4,32],black)
  add(row+'/outside-left',[8,y+8,4,32],white)
  add(row+'/outside-above',[24,y+52,192,3],white);add(row+'/outside-below',[24,y-7,192,3],white)
 add('orientation-marker',[237,161,4,4],black);add('paper-corner',[4,4,8,8],white)
 counts={}
 for dpi in [72,144]:
  scale=dpi//72;visits=sum(r['rect'][2]*r['rect'][3] for r in regions)*scale*scale
  models={}
  for name in ['paint-sh-with-caller-fill','leak-shading-black-into-both-colors','leak-gray-color-space']:
   wrong=0
   for r in regions:
    predicted=r['rgb']
    if r['id'].startswith('subject/'):
     if name=='paint-sh-with-caller-fill' and predicted==black:predicted=red
     elif name=='leak-shading-black-into-both-colors' and predicted in [red,blue]:predicted=black
     elif name=='leak-gray-color-space' and predicted==red:predicted=white
     elif name=='leak-gray-color-space' and predicted==blue:predicted=black
    if predicted!=r['rgb']:wrong+=r['rect'][2]*r['rect'][3]*scale*scale
   assert wrong>0;models[name]=wrong
  counts[str(dpi)]=dict(visits=visits,literal_wrong=0,wrong_models=models)
 o=dict(id=ID,license='MIT',clause='ISO 32000-1:2008 8.7.4.2 Table77',width=256,height=176,coordinates='PDF points bottom-left',regions=regions,model_checks=counts,scope='Direct sh uses its own DeviceGray shading colors and preserves the caller DeviceRGB fill red and stroke blue for following paints. No pattern ExtGState, alpha, group, gradient rounding or upstream-parity claim.')
 ob=(json.dumps(o,indent=2)+'\n').encode();(P/'oracle.json').write_bytes(ob)
 (P/'manifest.json').write_text(json.dumps(dict(cases=[dict(id=ID,file='original.pdf',sha256=sha(b),dpis=[72,144],license='MIT',annotations='none',user_unit=1)]),indent=2)+'\n')
 print(json.dumps(dict(pdf_bytes=len(b),pdf_sha256=sha(b),oracle_sha256=sha(ob),regions=len(regions),model_checks=counts),indent=2))
if __name__=='__main__':main()
