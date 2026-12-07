#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Original PDF corpus contributors
"""Original Indexed lookup byte-string semantics, raw RGB and flat controls."""
from pathlib import Path
import hashlib,json
P=Path(__file__).resolve().parent
ID='ISO-INDEXED-BYTE-LOOKUP-01'
PALETTE=bytes([254,255,0, 0,0,255, 255,0,0, 0,255,0])
ROWS=[[0,1,2,3],[3,2,0,1]]
def sha(b):return hashlib.sha256(b).hexdigest()
def stream(b,extra=''):
 return ('<< '+extra+' /Length '+str(len(b))+' >>\nstream\n').encode()+b+b'\nendstream'
def main():
 assert len(PALETTE)==12 and PALETTE[:2]==b'\xfe\xff'
 content='q 96 0 0 48 16 32 cm /Ix Do Q\nq 96 0 0 48 128 32 cm /Rgb Do Q\n'
 for r,row in enumerate(ROWS):
  for c,idx in enumerate(row):
   color=PALETTE[idx*3:idx*3+3]
   content+=' '.join(format(v/255,'.12f') for v in color)+f' rg {240+c*24} {56-r*24} 24 24 re f\n'
 content+='0 g 336 96 6 6 re f\n'
 samples=bytes(v for row in ROWS for v in row)
 rgb=bytes(v for idx in samples for v in PALETTE[idx*3:idx*3+3])
 objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 352 112] /CropBox [0 0 352 112] /Resources << /XObject << /Ix 5 0 R /Rgb 6 0 R >> >> /Contents 4 0 R >>',stream(content.encode()),stream(samples,'/Type /XObject /Subtype /Image /Width 4 /Height 2 /BitsPerComponent 8 /ColorSpace [/Indexed /DeviceRGB 3 <'+PALETTE.hex().upper()+'>] /Interpolate false'),stream(rgb,'/Type /XObject /Subtype /Image /Width 4 /Height 2 /BitsPerComponent 8 /ColorSpace /DeviceRGB /Interpolate false')]
 out=bytearray(b'%PDF-1.7\n% Original MIT binary Indexed lookup palette\n');offs=[]
 for i,o in enumerate(objs,1):offs.append(len(out));out.extend(f'{i} 0 obj\n'.encode()+o+b'\nendobj\n')
 start=len(out);out.extend(f'xref\n0 {len(objs)+1}\n0000000000 65535 f \n'.encode())
 for n in offs:out.extend(f'{n:010d} 00000 n \n'.encode())
 out.extend(f'trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode())
 for i,off in enumerate(offs,1):assert out[off:].startswith(f'{i} 0 obj\n'.encode())
 regions=[]
 for panel,x in [('indexed',16),('raw-rgb',128),('flat',240)]:
  for r,row in enumerate(ROWS):
   for c,idx in enumerate(row):regions.append(dict(id=f'{panel}/r{r}c{c}',rect=[x+c*24+4,56-r*24+4,16,16],rgb=list(PALETTE[idx*3:idx*3+3]),panel=panel,index=idx))
  for name,rect in [('left',[x-8,40,4,24]),('right',[x+100,40,4,24]),('below',[x+8,24,80,4]),('above',[x+8,84,80,4])]:regions.append(dict(id=panel+'/'+name,rect=rect,rgb=[255]*3,panel='paper'))
 regions.extend([dict(id='orientation-marker',rect=[337,97,4,4],rgb=[0]*3,panel='paper'),dict(id='paper-corner',rect=[4,4,8,8],rgb=[255]*3,panel='paper')])
 models={}
 # Models apply only to Indexed subject; raw RGB/flat controls keep their independent data.
 for dpi in [72,144]:
  s=dpi//72;checks={};visits=sum(r['rect'][2]*r['rect'][3] for r in regions)*s*s
  for mode in ['literal','strip-leading-two-bytes','reverse-palette-entry-order']:
   wrong=0
   table=PALETTE if mode=='literal' else PALETTE[2:]+bytes(2) if mode=='strip-leading-two-bytes' else b''.join(PALETTE[i*3:i*3+3] for i in [3,2,1,0])
   for r in regions:
    actual=list(table[r['index']*3:r['index']*3+3]) if r['panel']=='indexed' else r['rgb']
    if actual!=r['rgb']:wrong+=r['rect'][2]*r['rect'][3]*s*s
   checks[mode]=wrong
  assert checks['literal']==0 and all(checks[k]>0 for k in checks if k!='literal')
  models[str(dpi)]=dict(visits=visits,wrong=checks)
 o=dict(id=ID,license='MIT',clause='ISO 32000-1:2008 8.6.6.3; 7.9.2.4',width=352,height=112,coordinates='PDF points bottom-left',palette_hex=PALETTE.hex(),palette_bytes=12,indices=ROWS,regions=regions,model_checks=models,scope='Indexed lookup byte string preserves FE FF as two component bytes. Ordinary complete palette and in-range indices; raw RGB and independently painted flat controls. No text encoding, decoder recovery, clamp, interpolation edge or upstream parity claim.')
 ob=(json.dumps(o,indent=2)+'\n').encode();(P/'original.pdf').write_bytes(out);(P/'oracle.json').write_bytes(ob)
 (P/'manifest.json').write_text(json.dumps(dict(cases=[dict(id=ID,file='original.pdf',sha256=sha(out),dpis=[72,144],license='MIT',annotations='none',user_unit=1)]),indent=2)+'\n')
 print(json.dumps(dict(pdf_bytes=len(out),pdf_sha256=sha(out),oracle_sha256=sha(ob),regions=len(regions),model_checks=models),indent=2))
if __name__=='__main__':main()
