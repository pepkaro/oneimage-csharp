#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Original PDF corpus contributors
"""Original parent RGB Decode before Matte inversion; independent rational controls."""
from pathlib import Path
from fractions import Fraction as F
import hashlib,json
P=Path(__file__).resolve().parent
ID='ISO-IMAGE-DECODE-MATTE-02'
ENCODED=[16,48];DECODED=[239,207];ALPHA=[32,96]
def sha(b):return hashlib.sha256(b).hexdigest()
def stream(b,extra=''):return ('<< '+extra+' /Length '+str(len(b))+' >>\nstream\n').encode()+b+b'\nendstream'
def quant(v):return (2*v.numerator+v.denominator)//(2*v.denominator)
def clamp(v):return max(F(0),min(F(1),v))
def output(i,bg,mode):
 a=F(ALPHA[i],255);raw=F(ENCODED[i],255);cp=1-raw
 if mode=='inversion-before-component-Decode':color=1-clamp((raw-(1-a))/a)
 elif mode=='ignore-component-Decode':color=clamp((raw-(1-a))/a)
 elif mode=='ignore-Matte':color=cp
 else:color=(cp-(1-a))/a
 assert 0<=color<=1
 return quant(255*(color*a+F(bg,255)*(1-a)))
def main():
 for i in range(2):assert 255-ENCODED[i]==DECODED[i] and (F(DECODED[i],255)-(1-F(ALPHA[i],255)))/F(ALPHA[i],255)==F(1,2)
 c='1 1 1 rg 0 0 304 176 re f\n'
 for name,x in [('S',16),('C',112)]:
  c+=f'q 64 0 0 32 {x} 112 cm /{name} Do Q\n0 0 0 rg {x-4} 36 72 40 re f\nq 64 0 0 32 {x} 40 cm /{name} Do Q\n'
 for i in range(2):
  for bg,y in [(255,112)]:
   value=output(i,bg,'literal');c+=' '.join([format(value/255,'.12f')]*3)+f' rg {208+i*32} {y} 32 32 re f\n'
 c+='0 0 0 rg 204 36 72 40 re f\n'
 # Paint the independent lower flat cells on the black backdrop.
 for i in range(2):
  flat=F(13,204) if i==0 else F(output(i,0,'literal'),255)
  c+=' '.join([format(float(flat),'.12f')]*3)+f' rg {208+i*32} 40 32 32 re f\n'
 c+='0 g 292 164 6 6 re f\n'
 entry='/Type /XObject /Subtype /Image /Width 2 /Height 1 /ColorSpace /DeviceRGB /BitsPerComponent 8 /Interpolate false /SMask 7 0 R'
 mask='/Type /XObject /Subtype /Image /Width 2 /Height 1 /ColorSpace /DeviceGray /BitsPerComponent 8 /Interpolate false /Matte [1 1 1]'
 objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 304 176] /CropBox [0 0 304 176] /Group << /S /Transparency /CS /DeviceRGB >> /Resources << /XObject << /S 5 0 R /C 6 0 R >> >> /Contents 4 0 R >>',stream(c.encode()),stream(bytes(v for n in ENCODED for v in [n]*3),entry+' /Decode [1 0 1 0 1 0]'),stream(bytes(v for n in DECODED for v in [n]*3),entry),stream(bytes(ALPHA),mask)]
 out=bytearray(b'%PDF-1.7\n% Original MIT parent component Decode before Matte\n');offs=[]
 for i,o in enumerate(objs,1):offs.append(len(out));out.extend(f'{i} 0 obj\n'.encode()+o+b'\nendobj\n')
 start=len(out);out.extend(f'xref\n0 {len(objs)+1}\n0000000000 65535 f \n'.encode())
 for n in offs:out.extend(f'{n:010d} 00000 n \n'.encode())
 out.extend(f'trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode())
 for i,n in enumerate(offs,1):assert out[n:].startswith(f'{i} 0 obj\n'.encode())
 regions=[]
 for panel,x in [('component-Decode',16),('predecoded',112),('flat',208)]:
  for i in range(2):
   for bg,y in [(255,116),(0,44)]:
    value=output(i,bg,'literal');assert value==([239,207][i] if bg==255 else [16,48][i])
    regions.append(dict(id=f'{panel}/background-{bg}-cell-{i}',rect=[x+i*32+4,y,24,24],rgb=[value]*3,panel=panel,cell=i,background=bg))
  for name,r,black in [('black-frame-left',[x-3,44,2,24],True),('black-frame-right',[x+65,44,2,24],True),('paper-left',[x-8,120,4,16],False),('paper-right',[x+68,120,4,16],False),('paper-above',[x+8,148,48,4],False),('paper-between',[x+8,88,48,4],False),('paper-below',[x+8,28,48,4],False),('black-frame-above',[x+8,73,48,2],True),('black-frame-below',[x+8,37,48,2],True)]:regions.append(dict(id=panel+'/'+name,rect=r,rgb=[0]*3 if black else [255]*3,panel='guard'))
 regions.extend([dict(id='orientation-marker',rect=[293,165,4,4],rgb=[0]*3,panel='guard'),dict(id='paper-corner',rect=[4,4,8,8],rgb=[255]*3,panel='guard')])
 models={}
 for dpi in [72,144]:
  s=dpi//72;visits=sum(r['rect'][2]*r['rect'][3] for r in regions)*s*s;checks={}
  for mode in ['literal','inversion-before-component-Decode','ignore-component-Decode','ignore-Matte']:
   wrong=0;values={}
   for r in regions:
    actual=[output(r['cell'],r['background'],mode)]*3 if r['panel']=='component-Decode' else r['rgb'];area=r['rect'][2]*r['rect'][3]*s*s
    if actual!=r['rgb']:wrong+=area
   values={str(bg):[output(i,bg,mode) for i in range(2)] for bg in [0,255]}
   checks[mode]=dict(wrong=wrong,subject_values=values)
  assert checks['literal']['wrong']==0 and all(checks[k]['wrong']>0 for k in checks if k!='literal')
  models[str(dpi)]=dict(visits=visits,models=checks)
 o=dict(id=ID,license='MIT',clause='ISO 32000-1:2008 8.9.5.2; 11.6.5.3 Tables145/146',width=304,height=176,coordinates='PDF points bottom-left',encoded_parent_rgb=ENCODED,parent_decode=[1,0,1,0,1,0],decoded_preblended_rgb=DECODED,mask_alpha=ALPHA,mask_decode='default [0 1]',matte=[1,1,1],unblended_component_fraction='1/2',regions=regions,model_checks=models,scope='Parent RGB component Decode is included in Matte preblend inversion. Predecoded-image and flat RGB controls on white/black. No mask-Decode (#118), generic alpha precision, caller-mask fix or upstream parity credit.')
 o['revision_of']='ISO-IMAGE-DECODE-MATTE-01'
 o['calibration']=dict(patch='flat/background-0-cell-0',nominal_rgb8=16,fraction='13/204',code_units_fraction='65/4',pdf_literal='0.063725490196',reason='Independent interior point of common floor/nearest 16 bin; not a claim of equal continuous color to 16/255',image_regions_expected_values_and_tolerances='Unchanged')
 ob=(json.dumps(o,indent=2)+'\n').encode();(P/'original.pdf').write_bytes(out);(P/'oracle.json').write_bytes(ob)
 (P/'manifest.json').write_text(json.dumps(dict(cases=[dict(id=ID,file='original.pdf',sha256=sha(out),dpis=[72,144],license='MIT',annotations='none',user_unit=1)]),indent=2)+'\n')
 print(json.dumps(dict(pdf_bytes=len(out),pdf_sha256=sha(out),oracle_sha256=sha(ob),regions=len(regions),model_checks=models),indent=2))
if __name__=='__main__':main()
