# SPDX-License-Identifier: MIT
# Original ordinary null image soft-mask fallback; no external assets.
from pathlib import Path
import json,hashlib,base64,re
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
regions=[];commands=['1 g 0 0 512 112 re f']
for panel,label in enumerate(['subject-null-smask','omitted-smask-control','direct-stencil-control','flat-control']):
 dx=panel*128;origin=16+dx;y=24
 if panel<3:commands.append(f'q 0 g 96 0 0 64 {origin} {y} cm /{["N","O","M"][panel]} Do Q')
 for row in range(2):
  for col in range(4):
   paint=(row+col)%2==0;yy=y+(1-row)*32
   if panel==3 and paint:commands.append(f'0 g {origin+col*24} {yy} 24 32 re f')
   regions.append(dict(id=f'{label}/r{row}c{col}',rect=[origin+col*24+4,yy+4,16,24],rgb=[0 if paint else 255]*3))
 for name,r in [('left',[dx+4,24,4,64]),('right',[dx+116,24,4,64]),('below',[dx+16,12,96,4]),('above',[dx+16,96,96,4])]:regions.append(dict(id=label+'/'+name,rect=r,rgb=[255]*3))
def stream(entries,data):return f'<< {entries} /Length {len(data)} >>\nstream\n{data}\nendstream'
base='/Type /XObject /Subtype /Image /Width 4 /Height 2 /ColorSpace /DeviceGray /BitsPerComponent 8 /Interpolate false /Filter /ASCIIHexDecode'
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>',
'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 512 112] /CropBox [0 0 512 112] /Resources << /XObject << /N 5 0 R /O 6 0 R /M 7 0 R >> >> /Contents 4 0 R >>',
stream('','\n'.join(commands)+'\n'),
stream(base+' /SMask null /Mask 7 0 R','0000000000000000>'),
stream(base+' /Mask 7 0 R','0000000000000000>'),
stream('/Type /XObject /Subtype /Image /Width 4 /Height 2 /ImageMask true /BitsPerComponent 1 /Decode [0 1] /Interpolate false /Filter /ASCIIHexDecode','50A0>')]
pdf='%PDF-1.7\n% Original MIT null image soft-mask fallback; ASCII-only file\n';offsets=[0]
for i,obj in enumerate(objects,1):offsets.append(len(pdf));pdf+=f'{i} 0 obj\n{obj}\nendobj\n'
xref=len(pdf);pdf+=f'xref\n0 {len(objects)+1}\n0000000000 65535 f \n'+''.join(f'{x:010} 00000 n \n' for x in offsets[1:])+f'trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'
pb=pdf.encode('ascii');assert H(pb)=='690a9accc7cda3820903c2e76f5d87cbee4b7cd0f4fe505d2548c13da3582ee2'
for i,x in enumerate(offsets[1:],1):assert pb[x:].startswith(f'{i} 0 obj\n'.encode())
assert pb[xref:].startswith(b'xref\n')
for obj in objects:
 m=re.search(r'/Length (\d+) >>\nstream\n([\s\S]*)\nendstream$',obj)
 if m:assert int(m[1])==len(m[2])
oracle=dict(id='ISO-IMAGE-SMASK-NULL-FALLBACK-01',license='MIT',width=512,height=112,coordinate_system='PDF points, bottom-left',tolerance=0,regions=regions,scope='One optional null image-SMask entry must not suppress the valid explicit mask. No general null parsing, mask polarity or decoder novelty credit.')
ob=(json.dumps(oracle,indent=2)+'\n').encode();assert H(ob)=='24b35418d904f7202bd7528ee5070d1af659bcec74cc41b15e4665724dbb5552'
s=(P/'author-template.cs.txt').read_text()
s=s.replace('VerticalCharacterSpacingTests','NullImageSoftMaskFallbackTests').replace('SignedVerticalCharacterSpacingMatchesLiteralPositions','NullSoftMaskEntryLeavesTheExplicitImageMaskActive').replace('vertical-character-spacing','image-smask-null-fallback').replace('9.3.2/9.4.4: signed vertical Tc at normal horizontal scale.','7.3.7 / 8.9.6.3: a null image SMask entry is absent, so an explicit Mask remains active.').replace('[Trait("Section", "9.3.2")]','[Trait("Section", "7.3.7")]').replace('1008 * scale','512 * scale').replace('176 * scale','112 * scale').replace('int expectedVisits = 36240;','int expectedVisits = 17408;')
for name,b in [('Pdf',pb),('Oracle',ob)]:
 s=re.sub(r'(private const string '+name+r' = ")[^"]*(";)',lambda m:m[1]+base64.b64encode(b).decode()+m[2],s)
 s=re.sub(r'(Decode\('+name+r', ")[^"]*("\))',lambda m:m[1]+H(b)+m[2],s)
assert H(s.encode())=='120e4dbe75df8dac908f9b0f37b93506fdc0dc8582c83a721b3a25b344697ba9'
(P/'original.pdf').write_bytes(pb);(P/'oracle.json').write_bytes(ob);(P/'NullImageSoftMaskFallbackTests.cs').write_text(s)
print(json.dumps(dict(pdf_sha256=H(pb),oracle_sha256=H(ob),source_sha256=H(s.encode()),xref_offsets=offsets[1:],startxref=xref,regions=len(regions),compile='not run',reference_captures=0)))
