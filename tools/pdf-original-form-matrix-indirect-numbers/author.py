# SPDX-License-Identifier: MIT
# Original ordinary finite Form Matrix numeric-indirection witness.
from pathlib import Path
import json,hashlib,base64,re
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def generate():
 labels=['direct-control','array-object-control','indirect-numbers','identity-control','flat-control']
 probes=[('scaled-foot',[54,18,20,4],'scaled'),('scaled-stem',[36,28,8,8],'scaled'),('identity-foot',[24,10,6,4],'identity'),('identity-stem',[10,20,4,8],'identity'),('counter',[56,32,16,8],'paper'),('left-paper',[0,20,4,20],'paper'),('right-paper',[100,8,4,44],'paper'),('above-paper',[16,52,80,4],'paper'),('below-paper',[16,0,80,4],'paper'),('inner-paper',[20,20,8,8],'paper')]
 regions=[]
 for panel,label in enumerate(labels):
  kind='identity' if panel==3 else 'scaled'
  for name,r,want in probes:
   value=0 if want==kind else 255
   regions.append(dict(id=label+'/'+name,rect=[panel*112+r[0],*r[1:]],rgb=[value]*3))
 for name,r in [('bottom-left',[4,4,8,4]),('bottom-right',[532,4,8,4]),('top-left',[4,64,8,4]),('top-right',[532,64,8,4])]:regions.append(dict(id='page/'+name,rect=r,rgb=[255]*3))
 regions.append(dict(id='page/orientation',rect=[548,56,4,4],rgb=[0]*3))
 commands=['1 g 0 0 560 72 re f']
 for panel,name in enumerate(['D','A','N','I']):commands.append(f'q 1 0 0 1 {panel*112} 0 cm /{name} Do Q')
 commands+=['0 g 480 16 48 8 re f 480 24 16 16 re f','0 g 548 56 4 4 re f']
 content='\n'.join(commands)+'\n';formcontent='0 g 8 8 24 8 re f 8 16 8 16 re f\n'
 def stream(s,extra=''):return f'<< {extra} /Length {len(s)} >>\nstream\n{s}\nendstream'
 def form(matrix):return stream(formcontent,'/Type /XObject /Subtype /Form /FormType 1\n/BBox [0 0 40 40] /Matrix '+matrix+' /Resources << >>')
 objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 560 72] /CropBox [0 0 560 72]\n/Resources << /XObject << /D 5 0 R /A 6 0 R /N 7 0 R /I 8 0 R >> >> /Contents 4 0 R >>',stream(content),form('[2 0 0 1 16 8]'),form('9 0 R'),form('[10 0 R 11 0 R 11 0 R 12 0 R 13 0 R 14 0 R]'),form('[1 0 0 1 0 0]'),'[2 0 0 1 16 8]','2','0','1','16','8']
 pdf='%PDF-1.7\n% Original MIT Form Matrix indirect numbers; ASCII-only file\n';offsets=[]
 for i,obj in enumerate(objects,1):offsets.append(len(pdf));pdf+=f'{i} 0 obj\n{obj}\nendobj\n'
 xref=len(pdf);pdf+='xref\n0 15\n0000000000 65535 f \n'+''.join(f'{n:010d} 00000 n \n' for n in offsets)+f'trailer\n<< /Size 15 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'
 pb=pdf.encode('ascii')
 for i,x in enumerate(offsets,1):assert pb[x:].startswith(f'{i} 0 obj\n'.encode())
 assert pb[xref:].startswith(b'xref\n') and max(map(len,pb.splitlines()))<=255
 for m in re.finditer(rb'/Length (\d+) >>\nstream\n(.*?)\nendstream',pb,re.S):assert int(m[1])==len(m[2])
 oracle=dict(id='ISO-FORM-MATRIX-INDIRECT-NUMBERS-01',license='MIT',width=560,height=72,coordinate_system='PDF points, bottom-left',tolerance=0,regions=regions,scope='Six ordinary indirect numeric coefficients in a Form Matrix resolve before numeric validation and preserve scaling plus translation. Whole-array indirection, direct affine geometry, identity, BBox and state restoration are controls, not added cases.')
 ob=(json.dumps(oracle,indent=2)+'\n').encode('ascii')
 s=(P/'author-template.cs.txt').read_text().replace('VerticalCharacterSpacingTests','FormMatrixIndirectNumbersTests').replace('SignedVerticalCharacterSpacingMatchesLiteralPositions','IndirectNumericFormMatrixMatchesDirectAndFlatControls').replace('vertical-character-spacing','form-matrix-indirect-numbers').replace('9.3.2/9.4.4: signed vertical Tc at normal horizontal scale.','8.10.2/Table95 and7.3.10: Form Matrix resolves ordinary indirect numeric entries.').replace('[Trait("Section", "9.3.2")]','[Trait("Section", "8.10.2")]').replace('1008 * scale','560 * scale').replace('176 * scale','72 * scale').replace('int expectedVisits = 36240;','int expectedVisits = 6584;')
 for name,b in [('Pdf',pb),('Oracle',ob)]:
  s=re.sub(r'(private const string '+name+r' = ")[^"]*(";)',lambda m:m[1]+base64.b64encode(b).decode()+m[2],s)
  s=re.sub(r'(Decode\('+name+r', ")[^"]*("\))',lambda m:m[1]+H(b)+m[2],s)
 return pb,ob,s.encode(),dict(offsets=offsets,startxref=xref,objects=len(objects),maximum_line_bytes=max(map(len,pb.splitlines())),regions=len(regions))

if __name__=="__main__":
 pb,ob,cs,structure=generate()
 expected={'pdf': '5090363bf720eee9baa231226a348907d8041d60dd8c3742b7904c01ae05f5da', 'oracle': '37bb781605695bf0037b39c945fccdc28cd8b7dfdd13f785d12f2fb0a203453e', 'source': '0c7a0bc5a2a2eb94c53f42d67d853e2aeaa1cf3dfda1d6b3f77dfa9815ffbea9'}
 assert H(pb)==expected["pdf"] and H(ob)==expected["oracle"] and H(cs)==expected["source"]
 for n,b in [("original.pdf",pb),("oracle.json",ob),("FormMatrixIndirectNumbersTests.cs",cs)]:(P/n).write_bytes(b)
 print(json.dumps(dict(status="Exact source generation only; not compilation/rendering",hashes=expected,**structure)))
