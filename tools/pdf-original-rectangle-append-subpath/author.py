# SPDX-License-Identifier: MIT
# Original re append integration. No external assets.
from pathlib import Path
import json,hashlib,base64,re
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
commands=['1 g 0 0 800 112 re f'];regions=[]
labels=['subject','expanded-rectangle-control','flat-control','connector-negative-control','closure-edge-negative-control']
shapes=[[16,20,52,8],[60,24,8,48],[92,68,40,8],[92,92,40,8],[92,76,8,16],[124,76,8,16]]
for panel,label in enumerate(labels):
 dx=panel*160;p0=f'{dx+16} 24 m {dx+64} 24 l {dx+64} 72 l';commands.append('q 0 G 0 g 8 w 0 J 0 j 10 M')
 if label=='flat-control':
  for x,y,w,h in shapes:commands.append(f'{dx+x} {y} {w} {h} re f')
 else:
  rect=f'{dx+96} 72 m {dx+128} 72 l {dx+128} 96 l {dx+96} 96 l h' if label=='expanded-rectangle-control' else f'{dx+96} 72 32 24 re'
  commands.append(f'{p0} {rect} S')
  if label=='connector-negative-control':commands.append(f'{dx+64} 72 m {dx+96} 72 l S')
  if label=='closure-edge-negative-control':commands.append(f'{dx+64} 72 m {dx+16} 24 l S')
 commands.append('Q')
 for name,r,c in [
 ('prior-horizontal',[24,22,24,4],0),('prior-vertical',[62,36,4,24],0),
 ('no-connector',[76,70,12,4],0 if label=='connector-negative-control' else 255),
 ('no-prior-closure',[38,46,4,4],0 if label=='closure-edge-negative-control' else 255),
 ('rectangle-bottom',[100,70,24,4],0),('rectangle-top',[100,94,24,4],0),
 ('rectangle-left',[94,78,4,12],0),('rectangle-right',[126,78,4,12],0),
 ('rectangle-hole',[104,80,16,8],255),('lower-paper',[16,8,112,4],255),
 ('upper-paper',[16,104,112,4],255),('left-paper',[4,20,4,80],255),('right-paper',[148,20,4,80],255)]:
  regions.append(dict(id=label+'/'+name,rect=[dx+r[0]]+r[1:],rgb=[c]*3))
content='\n'.join(commands)+'\n'
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>',
'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 800 112] /CropBox [0 0 800 112] /Resources << >> /Contents 4 0 R >>',
f'<< /Length {len(content)} >>\nstream\n{content}\nendstream']
pdf='%PDF-1.7\n% Original MIT rectangle append subpath; ASCII-only file\n';offsets=[0]
for i,obj in enumerate(objects,1):offsets.append(len(pdf));pdf+=f'{i} 0 obj\n{obj}\nendobj\n'
xref=len(pdf);pdf+='xref\n0 5\n0000000000 65535 f \n'+''.join(f'{v:010} 00000 n \n' for v in offsets[1:])+f'trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'
pb=pdf.encode('ascii');assert H(pb)=='24b3e83e5420b52afdf535845cc70473bd315b662e8f1efb21ebc8f67dbca09d'
for i,x in enumerate(offsets[1:],1):assert pb[x:].startswith(f'{i} 0 obj\n'.encode())
assert pb[xref:].startswith(b'xref\n')
oracle=dict(id='ISO-RECTANGLE-APPEND-SUBPATH-01',license='MIT',width=800,height=112,coordinate_system='PDF points, bottom-left',tolerance=0,regions=regions,scope='One re-operator append integration assertion: preserve the prior open contour, start the rectangle as a separate complete subpath, and add no connector or closure edge. General m/h/caps/joins and rectangle shape are controls, not new credit.')
ob=(json.dumps(oracle,indent=2)+'\n').encode();assert H(ob)=='2bd9e4bd7f020d53b38917d7e6e56862c3389539e3eab9208c0db27909329698'
s=(P/'author-template.cs.txt').read_text().replace('VerticalCharacterSpacingTests','RectangleAppendSubpathTests').replace('SignedVerticalCharacterSpacingMatchesLiteralPositions','RectangleAppendsASeparateSubpathAndKeepsTheOpenContour').replace('vertical-character-spacing','rectangle-append-subpath').replace('9.3.2/9.4.4: signed vertical Tc at normal horizontal scale.','8.5.2.1 Table59: re appends a complete separate subpath and preserves the prior open contour.').replace('[Trait("Section", "9.3.2")]','[Trait("Section", "8.5.2.1")]').replace('1008 * scale','800 * scale').replace('176 * scale','112 * scale').replace('int expectedVisits = 36240;','int expectedVisits = 11040;')
for name,b in [('Pdf',pb),('Oracle',ob)]:
 s=re.sub(r'(private const string '+name+r' = ")[^"]*(";)',lambda m:m[1]+base64.b64encode(b).decode()+m[2],s)
 s=re.sub(r'(Decode\('+name+r', ")[^"]*("\))',lambda m:m[1]+H(b)+m[2],s)
assert H(s.encode())=='43dff020ceaf86454c56e6705ecba8f0da541038c477b731562d8a619fd62bc5'
(P/'original.pdf').write_bytes(pb);(P/'oracle.json').write_bytes(ob);(P/'RectangleAppendSubpathTests.cs').write_text(s)
print(json.dumps(dict(pdf_sha256=H(pb),oracle_sha256=H(ob),source_sha256=H(s.encode()),regions=len(regions),offsets=offsets[1:],startxref=xref,generator_replay='complete',compiled=False)))
