# SPDX-License-Identifier: MIT
# Original explicit ExtGState LJ zero versus omission; no external assets.
from pathlib import Path
import json,hashlib,base64,re
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
labels=['explicit-zero','omission-control','direct-miter-control','flat-miter-control','flat-bevel-control']
kinds=['miter','bevel','miter','miter','bevel']
probes=[('horizontal-body',[32,24,24,16]),('vertical-body',[80,64,16,24]),('common-join',[88,36,8,8]),('miter-only-corner',[100,16,4,4]),('inner-paper',[48,68,8,16]),('lower-paper',[24,0,84,4]),('upper-paper',[72,108,32,4]),('left-paper',[8,24,4,72]),('right-paper',[116,12,4,84]),('bevel-kept-corner',[92,28,4,4])]
commands=['1 g 0 0 640 128 re f'];regions=[]
for i,label in enumerate(labels):
 commands.append(f'q 1 0 0 1 {i*128} 0 cm 0 G 0 g 2 w 0 J 10 M [] 0 d')
 if i==0:commands.append('2 j /Width gs /Miter gs 24 32 m 88 32 l 88 96 l S')
 elif i==1:commands.append('2 j /Width gs 24 32 m 88 32 l 88 96 l S')
 elif i==2:commands.append('40 w 0 j 24 32 m 88 32 l 88 96 l S')
 elif i==3:commands.append('24 12 84 40 re f 68 52 40 44 re f')
 else:commands.append('24 12 m 88 12 l 108 32 l 108 96 l 68 96 l 68 52 l 24 52 l h f')
 commands.append('Q')
 for name,r in probes:
  paper='paper' in name or (name=='miter-only-corner' and kinds[i]=='bevel')
  value=255 if paper else 0
  regions.append(dict(id=label+'/'+name,rect=[i*128+r[0],r[1],r[2],r[3]],rgb=[value]*3))
content='\n'.join(commands)+'\n'
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 640 128] /CropBox [0 0 640 128] /Resources << /ExtGState << /Width << /Type /ExtGState /LW 40 >> /Miter << /Type /ExtGState /LJ 0 >> >> >> /Contents 4 0 R >>',f'<< /Length {len(content)} >>\nstream\n{content}\nendstream']
pdf='%PDF-1.7\n% Original MIT explicit ExtGState LJ zero; ASCII-only file\n';offsets=[]
for i,obj in enumerate(objects,1):offsets.append(len(pdf));pdf+=f'{i} 0 obj\n{obj}\nendobj\n'
xref=len(pdf);pdf+='xref\n0 5\n0000000000 65535 f \n'+''.join(f'{v:010d} 00000 n \n' for v in offsets)+f'trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'
pb=pdf.encode('ascii')
for i,x in enumerate(offsets,1):assert pb[x:].startswith(f'{i} 0 obj\n'.encode())
assert pb[xref:].startswith(b'xref\n')
oracle=dict(id='ISO-EXTGSTATE-LJ-ZERO-01',license='MIT',width=640,height=128,coordinate_system='PDF points, bottom-left',tolerance=0,regions=regions,scope='Explicit ExtGState LJ=0 overrides a prior bevel join while an ExtGState omitting LJ retains it. General join geometry, line width, miter-limit thresholds, caps and q/Q are controls, not newly credited assertions.')
ob=(json.dumps(oracle,indent=2)+'\n').encode('ascii')
s=(P/'author-template.cs.txt').read_text().replace('VerticalCharacterSpacingTests','ExtGStateJoinZeroTests').replace('SignedVerticalCharacterSpacingMatchesLiteralPositions','ExplicitZeroJoinOverridesBevelWhileOmissionRetainsIt').replace('vertical-character-spacing','extgstate-join-zero').replace('9.3.2/9.4.4: signed vertical Tc at normal horizontal scale.','8.4.5/Table58: explicit LJ zero overrides prior bevel state; omission retains it.').replace('[Trait("Section", "9.3.2")]','[Trait("Section", "8.4.5")]').replace('1008 * scale','640 * scale').replace('176 * scale','128 * scale').replace('int expectedVisits = 36240;','int expectedVisits = 10400;')
for name,b in [('Pdf',pb),('Oracle',ob)]:
 s=re.sub(r'(private const string '+name+r' = ")[^"]*(";)',lambda m:m[1]+base64.b64encode(b).decode()+m[2],s)
 s=re.sub(r'(Decode\('+name+r', ")[^"]*("\))',lambda m:m[1]+H(b)+m[2],s)
assert H(pb)=='b1ce4b2a4bd62e326f6c6f1ab9f6230c957a9af1f95380a68449ceefef1a1cba'
assert H(ob)=='b6e3768f28a6a8a589ff596477e7db73b8a981ae2773b8a0632bf217ef1bdec1'
assert H(s.encode())=='772a71254743b950db1d27087c3d60327e0d923df5f74b196537d1dc65a56ebf'
for name,b in [('original.pdf',pb),('oracle.json',ob),('ExtGStateJoinZeroTests.cs',s.encode())]:(P/name).write_bytes(b)
print(json.dumps(dict(pdf_sha256=H(pb),oracle_sha256=H(ob),source_sha256=H(s.encode()),regions=len(regions),offsets=offsets,startxref=xref,compiled=False)))
