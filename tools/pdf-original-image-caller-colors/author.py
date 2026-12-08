#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Original PDF corpus contributors
"""Original opaque image colors stay local to image; following caller paints retain colors."""
from pathlib import Path
import hashlib,json
P=Path(__file__).resolve().parent
ID='ISO-IMAGE-CALLER-COLORS-01'
COLORS=[[255,0,0],[0,255,0],[0,0,255],[255,255,0]]
def sha(b):return hashlib.sha256(b).hexdigest()
def stream(b,extra=''):return ('<< '+extra+' /Length '+str(len(b))+' >>\nstream\n').encode()+b+b'\nendstream'
def main():
 c='''0 g 80 96 128 64 re f
q
48 0 0 48 16 104 cm
1 g 0 0 1 RG 0.25 w 0 J
/Im0 Do
1.5 0 1 1 re f
3 0.5 m 3.75 0.5 l S
Q
0 g 80 16 128 64 re f
'''
 for i,color in enumerate(COLORS):
  x=16+(i%2)*24;y=24+(1-i//2)*24
  c+=' '.join(str(v//255) for v in color)+f' rg {x} {y} 24 24 re f\n'
 c+='1 g 88 24 48 48 re f\n0 0 1 rg 160 42 36 12 re f\n0 g 228 164 6 6 re f\n'
 objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 240 176] /CropBox [0 0 240 176] /Resources << /XObject << /Im0 5 0 R >> >> /Contents 4 0 R >>',stream(c.encode()),stream(bytes(v for color in COLORS for v in color),'/Type /XObject /Subtype /Image /Width 2 /Height 2 /ColorSpace /DeviceRGB /BitsPerComponent 8 /Interpolate false')]
 out=bytearray(b'%PDF-1.7\n% Original MIT image and caller paint colors\n');offs=[]
 for i,o in enumerate(objs,1):offs.append(len(out));out.extend(f'{i} 0 obj\n'.encode()+o+b'\nendobj\n')
 start=len(out);out.extend(f'xref\n0 {len(objs)+1}\n0000000000 65535 f \n'.encode())
 for n in offs:out.extend(f'{n:010d} 00000 n \n'.encode())
 out.extend(f'trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode())
 for i,n in enumerate(offs,1):assert out[n:].startswith(f'{i} 0 obj\n'.encode())
 regions=[]
 for panel,dy in [('subject',0),('flat',-80)]:
  for i,color in enumerate(COLORS):regions.append(dict(id=panel+f'/image-cell-{i}',rect=[20+(i%2)*24,108+(1-i//2)*24+dy,16,16],rgb=color))
  probes=[('caller-white-fill',[92,108,40,40],[255,255,255]),('caller-blue-stroke',[164,124,28,8],[0,0,255]),('black-fill-right',[140,112,8,32],[0,0,0]),('black-fill-left',[82,108,4,40],[0,0,0]),('black-fill-below',[92,98,40,4],[0,0,0]),('black-fill-above',[92,154,40,4],[0,0,0]),('black-stroke-above',[164,138,28,4],[0,0,0]),('black-stroke-below',[164,114,28,4],[0,0,0]),('black-backdrop-right',[200,108,4,40],[0,0,0]),('paper-right',[212,108,4,40],[255,255,255]),('paper-image-above',[20,156,40,4],[255,255,255]),('paper-image-left',[8,108,4,40],[255,255,255]),('paper-image-below',[20,96,40,4],[255,255,255])]
  for name,r,color in probes:r=r.copy();r[1]+=dy;regions.append(dict(id=panel+'/'+name,rect=r,rgb=color))
 regions.extend([dict(id='orientation-marker',rect=[229,165,4,4],rgb=[0,0,0]),dict(id='paper-corner',rect=[4,4,8,8],rgb=[255,255,255])])
 models={}
 for dpi in [72,144]:
  s=dpi//72;wrong={};visits=sum(r['rect'][2]*r['rect'][3] for r in regions)*s*s
  for model in ['literal','image-uses-caller-white','image-color-leaks-into-fill','image-color-leaks-into-both','image-colorspace-reinterprets-white-as-red']:
   count=0
   for r in regions:
    value=r['rgb']
    if r['id'].startswith('subject/image-cell-') and model=='image-uses-caller-white':value=[255]*3
    if r['id']=='subject/caller-white-fill':
     if model in ['image-color-leaks-into-fill','image-color-leaks-into-both']:value=COLORS[-1]
     if model=='image-colorspace-reinterprets-white-as-red':value=[255,0,0]
    if r['id']=='subject/caller-blue-stroke' and model=='image-color-leaks-into-both':value=COLORS[-1]
    if value!=r['rgb']:count+=r['rect'][2]*r['rect'][3]*s*s
   wrong[model]=count
  assert wrong['literal']==0 and all(wrong[k]>0 for k in wrong if k!='literal')
  models[str(dpi)]=dict(visits=visits,wrong=wrong)
 o=dict(id=ID,license='MIT',clause='ISO 32000-1:2008 8.9.3; 8.6.8 Table74; 8.8.1 Table87',width=240,height=176,coordinates='PDF points bottom-left',image_rgb=COLORS,regions=regions,model_checks=models,scope='An ordinary RGB Image XObject paints its own samples, while following caller DeviceGray white fill and RGB blue stroke stay selected. No q/Q or color selection between Do and following paints. Independent flat controls; no alpha, color-management precision or upstream parity claim.')
 ob=(json.dumps(o,indent=2)+'\n').encode();(P/'original.pdf').write_bytes(out);(P/'oracle.json').write_bytes(ob)
 (P/'manifest.json').write_text(json.dumps(dict(cases=[dict(id=ID,file='original.pdf',sha256=sha(out),dpis=[72,144],license='MIT',annotations='none',user_unit=1)]),indent=2)+'\n')
 print(json.dumps(dict(pdf_bytes=len(out),pdf_sha256=sha(out),oracle_sha256=sha(ob),regions=len(regions),model_checks=models),indent=2))
if __name__=='__main__':main()
