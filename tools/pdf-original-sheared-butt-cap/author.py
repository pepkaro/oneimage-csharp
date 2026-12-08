# SPDX-License-Identifier: MIT
# Original ordinary finite butt-cap stroke under shear; no external assets.
from pathlib import Path
import base64,hashlib,json,re
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
labels=['subject','flat-control','identity-stroke-control','device-restroke-negative-control']
commands=['1 g 0 0 576 96 re f'];regions=[]
for panel,label in enumerate(labels):
 dx=panel*144
 commands.append('q 0 G 0 g 32 w 0 J [] 0 d')
 if panel==0:commands.append(f'1 0 1 1 {dx-48} 0 cm 32 48 m 96 48 l S')
 elif panel==1:commands.append(f'{dx+16} 32 m {dx+80} 32 l {dx+112} 64 l {dx+48} 64 l h f')
 elif panel==2:commands.append(f'{dx+32} 48 m {dx+96} 48 l S')
 else:commands.append(f'{dx+32} 32 64 32 re f')
 commands.append('Q')
 for name,r,c in [
 ('body',[52,40,24,16],0),('start-lower-wedge',[26,34,2,4],0 if panel<2 else 255),
 ('start-upper-notch',[34,58,2,4],255 if panel<2 else 0),
 ('end-lower-notch',[90,34,2,4],255 if panel<2 else 0),
 ('end-upper-wedge',[100,58,2,4],0 if panel<2 else 255),
 ('lower-paper',[16,16,96,4],255),('upper-paper',[16,76,96,4],255),
 ('left-paper',[4,32,4,32],255),('right-paper',[124,32,4,32],255)]:
  regions.append(dict(id=label+'/'+name,rect=[dx+r[0]]+r[1:],rgb=[c]*3))
content='\n'.join(commands)+'\n'
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>',
'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 576 96] /CropBox [0 0 576 96] /Resources << >> /Contents 4 0 R >>',
f'<< /Length {len(content)} >>\nstream\n{content}\nendstream']
pdf='%PDF-1.7\n% Original MIT finite sheared butt-cap stroke; ASCII-only file\n';offsets=[]
for i,obj in enumerate(objects,1):offsets.append(len(pdf));pdf+=f'{i} 0 obj\n{obj}\nendobj\n'
xref=len(pdf);pdf+='xref\n0 5\n0000000000 65535 f \n'+''.join(f'{v:010d} 00000 n \n' for v in offsets)+f'trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'
pb=pdf.encode('ascii')
for i,offset in enumerate(offsets,1):assert pb[offset:].startswith(f'{i} 0 obj\n'.encode())
assert pb[xref:].startswith(b'xref\n')
oracle=dict(id='ISO-SHEARED-BUTT-CAP-01',license='MIT',width=576,height=96,coordinate_system='PDF points, bottom-left',tolerance=0,regions=regions,scope='One finite nonzero-width butt-cap stroke under a shear CTM, compared with an independently specified parallelogram. Identity stroke and a device-space restroking wrong model are separate controls. No hairline, dash, font, image or degenerate-path claim.')
ob=(json.dumps(oracle,indent=2)+'\n').encode('ascii')
s=(P/'author-template.cs.txt').read_text().replace('VerticalCharacterSpacingTests','ShearedButtCapTests').replace('SignedVerticalCharacterSpacingMatchesLiteralPositions','FiniteButtCapsFollowTheShearedUserSpaceOutline').replace('vertical-character-spacing','sheared-butt-cap').replace('9.3.2/9.4.4: signed vertical Tc at normal horizontal scale.','8.4.3.2/8.4.3.3: a finite butt-cap stroke outline follows its shear CTM.').replace('[Trait("Section", "9.3.2")]','[Trait("Section", "8.4.3.2")]').replace('1008 * scale','576 * scale').replace('176 * scale','96 * scale').replace('int expectedVisits = 36240;','int expectedVisits = 5760;')
for name,b in [('Pdf',pb),('Oracle',ob)]:
 s=re.sub(r'(private const string '+name+r' = ")[^"]*(";)',lambda m:m[1]+base64.b64encode(b).decode()+m[2],s)
 s=re.sub(r'(Decode\('+name+r', ")[^"]*("\))',lambda m:m[1]+H(b)+m[2],s)
assert H(pb)=='aef738f0acd1379a330ac5c985ab5653b2b7a0507d629105ec82bedb334254af'
assert H(ob)=='918a1b53f31059e9d236f052fed8a82526bae7e3759a1ac2daabd139712f8cd9'
assert H(s.encode())=='3ecd1ff1431021285ee09b7c2d4a12f3a0d6973b302e0003ccc32438d5bc05d6'
(P/'original.pdf').write_bytes(pb);(P/'oracle.json').write_bytes(ob);(P/'ShearedButtCapTests.cs').write_text(s)
print(json.dumps(dict(pdf_sha256=H(pb),oracle_sha256=H(ob),source_sha256=H(s.encode()),regions=len(regions),offsets=offsets,startxref=xref,compiled=False)))
