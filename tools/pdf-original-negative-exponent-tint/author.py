# SPDX-License-Identifier: MIT
# Original ordinary reciprocal tint transform. No external assets.
from pathlib import Path
import json,hashlib,base64,re
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
labels=['negative-exponent','constant-tint-control','flat-control']
tints=[0.25,0.5,1];ys=[24,68,112];values=[255,255,0]
regions=[];commands=['1 g 0 0 360 168 re f']
for panel in range(3):
 for row in range(3):
  x=panel*120+24;y=ys[row];v=values[row]
  commands.append(f'{0 if v==255 else 1} g {x} {y} 72 28 re f')
  if panel==0:commands.append(f'q /Reciprocal cs {tints[row]} scn {x} {y} 72 28 re f Q')
  elif panel==1:commands.append(f'q /{"White" if v==255 else "Black"} cs 0.5 scn {x} {y} 72 28 re f Q')
  else:commands.append(f'{1 if v==255 else 0} g {x} {y} 72 28 re f')
  for name,r,c in [('interior',[x+8,y+6,56,16],v),('above',[x+8,y+32,56,4],255),('below',[x+8,y-8,56,4],255),('left',[x-8,y+6,4,16],255),('right',[x+76,y+6,4,16],255)]:
   regions.append(dict(id=f'{labels[panel]}/tint-{row}/{name}',rect=r,rgb=[c]*3))
for name,r in [('bottom-left',[4,4,8,8]),('bottom-right',[344,4,8,8]),('top-left',[4,152,8,8]),('top-right',[328,152,8,8])]:regions.append(dict(id='page/'+name,rect=r,rgb=[255]*3))
commands.append('0 g 352 156 4 4 re f');regions.append(dict(id='page/marker',rect=[352,156,4,4],rgb=[0]*3))
content='\n'.join(commands)+'\n'
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 360 168] /CropBox [0 0 360 168] /Resources << /ColorSpace << /Reciprocal [/Separation /OriginalReciprocalInk /DeviceGray 5 0 R] /White [/Separation /OriginalWhiteControl /DeviceGray 6 0 R] /Black [/Separation /OriginalBlackControl /DeviceGray 7 0 R] >> >> /Contents 4 0 R >>',f'<< /Length {len(content)} >>\nstream\n{content}\nendstream','<< /FunctionType 2 /Domain [0.25 1] /Range [0 1] /C0 [-1] /C1 [0] /N -1 >>','<< /FunctionType 2 /Domain [0 1] /Range [0 1] /C0 [1] /C1 [1] /N 1 >>','<< /FunctionType 2 /Domain [0 1] /Range [0 1] /C0 [0] /C1 [0] /N 1 >>']
pdf='%PDF-1.7\n% Original MIT reciprocal tint; ASCII-only file\n';offsets=[]
for i,obj in enumerate(objects,1):offsets.append(len(pdf));pdf+=f'{i} 0 obj\n{obj}\nendobj\n'
xref=len(pdf);pdf+='xref\n0 8\n0000000000 65535 f \n'+''.join(f'{v:010d} 00000 n \n' for v in offsets)+f'trailer\n<< /Size 8 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'
pb=pdf.encode('ascii')
for i,x in enumerate(offsets,1):assert pb[x:].startswith(f'{i} 0 obj\n'.encode())
assert pb[xref:].startswith(b'xref\n')
oracle=dict(id='ISO-NEGATIVE-EXPONENT-TINT-01',license='MIT',width=360,height=168,coordinate_system='PDF points, bottom-left',tolerance=0,regions=regions,scope="Negative integer exponent N=-1 on a strictly positive function Domain, integrated through an ordinary Separation alternate DeviceGray paint route. Arithmetic helper negative powers, basic Separation, Range clipping and N=0/positive exponents are existing controls, not newly credited.")
ob=(json.dumps(oracle,indent=2)+'\n').encode('ascii')
s=(P/'author-template.cs.txt').read_text().replace('VerticalCharacterSpacingTests','NegativeExponentTintTests').replace('SignedVerticalCharacterSpacingMatchesLiteralPositions','NegativeIntegerExponentUsesReciprocalOnPositiveDomain').replace('vertical-character-spacing','negative-exponent-tint').replace('9.3.2/9.4.4: signed vertical Tc at normal horizontal scale.','7.10.3: legal negative integer exponent on a strictly positive Domain.').replace('[Trait("Section", "9.3.2")]','[Trait("Section", "7.10.3")]').replace('1008 * scale','360 * scale').replace('176 * scale','168 * scale').replace('int expectedVisits = 36240;','int expectedVisits = 13520;')
for name,b in [('Pdf',pb),('Oracle',ob)]:
 s=re.sub(r'(private const string '+name+r' = ")[^"]*(";)',lambda m:m[1]+base64.b64encode(b).decode()+m[2],s)
 s=re.sub(r'(Decode\('+name+r', ")[^"]*("\))',lambda m:m[1]+H(b)+m[2],s)
assert H(pb)=='39cd2013a925fba92ce4f15d463ee2f47ce3036652b312909a0b69b861864f31'
assert H(ob)=='206485388761cb20576ddaa888aaf7cc22044c0d405f9095c88848f2b9ac71c8'
assert H(s.encode())=='8f1903d24e0864f51e68b7d89e6774fda4ff6446710f2b5fdabdd24842304348'
for name,b in [('original.pdf',pb),('oracle.json',ob),('NegativeExponentTintTests.cs',s.encode())]:(P/name).write_bytes(b)
print(json.dumps(dict(status='Generator replay only; not a render or compile',pdf_sha256=H(pb),oracle_sha256=H(ob),source_sha256=H(s.encode()),regions=len(regions),offsets=offsets,startxref=xref)))
