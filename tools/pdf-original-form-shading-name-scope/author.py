# SPDX-License-Identifier: MIT
# Ordinary original Form-local Shading name lookup; no external assets.
from pathlib import Path
import json,hashlib,base64,re
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
boxes={'A':[8,8,40,56],'B':[56,8,88,56],'P':[8,24,88,40]};order=['A','B','A','P']
probes=[('left-low',[16,12,16,8]),('right-low',[64,12,16,8]),('middle-left',[16,28,16,8]),('middle-center',[44,28,8,8]),('middle-right',[64,28,16,8]),('left-high',[16,44,16,8]),('right-high',[64,44,16,8]),('lower-paper',[8,0,80,4]),('upper-paper',[8,60,80,4]),('left-paper',[0,8,4,48]),('right-paper',[92,8,4,48])]
commands=['1 g 0 0 448 160 re f'];regions=[]
for row in range(2):
 for i,key in enumerate(order):
  dx,dy=8+i*112,88 if row==0 else 8;b=boxes[key]
  commands.append(f'q 1 0 0 1 {dx} {dy} cm')
  if row==0:commands.append('/Sh0 sh' if key=='P' else '/'+key+' Do')
  else:commands.append(f'0 g {b[0]} {b[1]} {b[2]-b[0]} {b[3]-b[1]} re f')
  commands.append('Q');label=('subject' if row==0 else 'flat')+'-'+str(i)+'-'+key
  for name,r in probes:
   x,y=r[0]+r[2]/2,r[1]+r[3]/2
   value=0 if b[0]<x<b[2] and b[1]<y<b[3] else 255
   regions.append(dict(id=label+'/'+name,rect=[dx+r[0],dy+r[1],r[2],r[3]],rgb=[value]*3))
def stream(body,entries):return f'<< {entries} /Length {len(body)} >>\nstream\n{body}\nendstream'
def shade(b):return '<< /ShadingType 2 /ColorSpace /DeviceGray /Coords [0 0 96 0] /Extend [true true] /BBox ['+' '.join(str(v) for v in b)+'] /Function << /FunctionType 2 /Domain [0 1] /Range [0 1] /C0 [0] /C1 [0] /N 1 >> >>'
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 448 160] /CropBox [0 0 448 160] /Resources << /XObject << /A 8 0 R /B 9 0 R >> /Shading << /Sh0 7 0 R >> >> /Contents 4 0 R >>',stream('\n'.join(commands)+'\n',''),shade(boxes['A']),shade(boxes['B']),shade(boxes['P']),stream('/Sh0 sh\n','/Type /XObject /Subtype /Form /FormType 1 /BBox [0 0 96 64] /Resources << /Shading << /Sh0 5 0 R >> >>'),stream('/Sh0 sh\n','/Type /XObject /Subtype /Form /FormType 1 /BBox [0 0 96 64] /Resources << /Shading << /Sh0 6 0 R >> >>')]
pdf='%PDF-1.7\n% Original MIT Form-local shading name selection; ASCII-only file\n';offsets=[]
for i,obj in enumerate(objects,1):offsets.append(len(pdf));pdf+=f'{i} 0 obj\n{obj}\nendobj\n'
xref=len(pdf);pdf+=f'xref\n0 {len(objects)+1}\n0000000000 65535 f \n'+''.join(f'{v:010d} 00000 n \n' for v in offsets)+f'trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'
pb=pdf.encode('ascii')
for i,x in enumerate(offsets,1):assert pb[x:].startswith(f'{i} 0 obj\n'.encode())
assert pb[xref:].startswith(b'xref\n')
o=dict(id='ISO-FORM-SHADING-NAME-SCOPE-01',license='MIT',width=448,height=160,coordinate_system='PDF points, bottom-left',tolerance=0,regions=regions,scope="Sh0 resolves through each Form's complete local Shading dictionary for A-B-A invocations, then through the restored page Shading dictionary. BBox geometry and constant axial painting are controls, not new general coverage.")
ob=(json.dumps(o,indent=2)+'\n').encode('ascii')
s=(P/'author-template.cs.txt').read_text().replace('VerticalCharacterSpacingTests','FormShadingNameScopeTests').replace('SignedVerticalCharacterSpacingMatchesLiteralPositions','ShadingNameUsesEachFormThenThePageDictionary').replace('vertical-character-spacing','form-shading-name-scope').replace('9.3.2/9.4.4: signed vertical Tc at normal horizontal scale.',"7.8.3/8.7.4.2: sh resolves names in the active content stream's resource dictionary.").replace('[Trait("Section", "9.3.2")]','[Trait("Section", "7.8.3")]').replace('1008 * scale','448 * scale').replace('176 * scale','160 * scale').replace('int expectedVisits = 36240;','int expectedVisits = 14848;')
for name,b in [('Pdf',pb),('Oracle',ob)]:
 s=re.sub(r'(private const string '+name+r' = ")[^"]*(";)',lambda m:m[1]+base64.b64encode(b).decode()+m[2],s)
 s=re.sub(r'(Decode\('+name+r', ")[^"]*("\))',lambda m:m[1]+H(b)+m[2],s)
assert H(pb)=='9015428ed06d323b9411fa1475215adcf4f3cd84fd586e0bb12643427dd5a870'
assert H(ob)=='1d66672354ee2b6d641695234a77cb24109380d6364a63c328c79c428b937b6d'
assert H(s.encode())=='59f7ea81d9580affec57450550561de432a8c81749cc1efa95fbffff699891f5'
for name,b in [('original.pdf',pb),('oracle.json',ob),('FormShadingNameScopeTests.cs',s.encode())]:(P/name).write_bytes(b)
print(json.dumps(dict(pdf_sha256=H(pb),oracle_sha256=H(ob),source_sha256=H(s.encode()),regions=len(regions),offsets=offsets,startxref=xref,compiled=False)))
