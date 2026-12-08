# SPDX-License-Identifier: MIT
# Original ordinary Type3 geometric marker: glyph units versus text-space Tc.
from pathlib import Path
import json,base64,hashlib,re
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
LABELS=['subject','zero-Tc-control','positioned-control','flat-control']
ORIGINS=[[16,44,72],[16,36,56],[16,44,72],[16,44,72]]
def stream(s):return f'<< /Length {len(s.encode())} >>\nstream\n{s}\nendstream'
def generate():
 regions=[];content=['1 g 0 0 576 80 re f']
 for panel,label in enumerate(LABELS):
  dx=144*panel;origins=ORIGINS[panel]
  if label=='flat-control':content.append('0 g '+' '.join(f'{dx+x} 32 16 8 re f' for x in origins))
  elif label=='positioned-control':content.append('0 g BT /F 20 Tf 0 Tc 0 Tw 100 Tz 0 Ts 0 Tr '+' '.join(f'1 0 0 1 {dx+x} 32 Tm (A) Tj' for x in origins)+' ET')
  else:content.append(f'0 g BT /F 20 Tf {0 if label=="zero-Tc-control" else 8} Tc 0 Tw 100 Tz 0 Ts 0 Tr 1 0 0 1 {dx+16} 32 Tm (AAA) Tj ET')
  for x in range(0,128,4):
   color=0 if any(ox<x+2<ox+16 for ox in origins) else 255
   regions.append(dict(id=label+f'/sample-x{x+1}',rect=[dx+x+1,34,2,4],rgb=[color]*3))
  for n,r in [('above',[8,56,120,4]),('below',[8,16,120,4]),('left-paper',[2,24,4,24]),('right-paper',[128,24,4,24])]:regions.append(dict(id=label+'/'+n,rect=[dx+r[0],*r[1:]],rgb=[255]*3))
 content.append('0 g 564 64 4 4 re f')
 for n,r in [('bottom-left',[4,4,8,4]),('bottom-right',[552,4,8,4]),('top-left',[4,72,8,4]),('top-right',[552,72,8,4])]:regions.append(dict(id='page/'+n,rect=r,rgb=[255]*3))
 regions.append(dict(id='page/orientation',rect=[565,65,2,2],rgb=[0]*3))
 font='<< /Type /Font /Subtype /Type3 /Name /OriginalUnitMarker /FontBBox [0 0 400 400]\n/FontMatrix [.002 0 0 .001 0 0] /CharProcs << /originalMarker 6 0 R >>\n/Encoding << /Type /Encoding /Differences [65 /originalMarker] >>\n/FirstChar 65 /LastChar 65 /Widths 7 0 R /Resources << >> >>'
 objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 576 80] /CropBox [0 0 576 80]\n/Resources << /Font << /F 5 0 R >> >> /Contents 4 0 R >>',stream('\n'.join(content)+'\n'),font,stream('500 0 0 0 400 400 d1\n0 0 400 400 re f\n'),'[500]']
 text='%PDF-1.7\n% Original MIT glyph-unit versus text-space marker\n';offsets=[]
 for i,obj in enumerate(objects,1):offsets.append(len(text));text+=f'{i} 0 obj\n{obj}\nendobj\n'
 xref=len(text);text+='xref\n0 8\n0000000000 65535 f \n'+''.join(f'{o:010d} 00000 n \n' for o in offsets)+f'trailer\n<< /Size 8 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n';pdf=text.encode('ascii')
 for i,o in enumerate(offsets,1):assert pdf[o:].startswith(f'{i} 0 obj\n'.encode())
 assert pdf[xref:].startswith(b'xref\n') and max(map(len,pdf.splitlines()))<=255
 for m in re.finditer(rb'/Length (\d+) >>\nstream\n(.*?)\nendstream',pdf,re.S):assert int(m[1])==len(m[2])
 oracle=dict(id='ISO-TYPE3-FONTMATRIX-CHAR-SPACING-01',license='MIT',width=576,height=80,coordinate_system='PDF points, bottom-left',tolerance=0,regions=regions,scope='Only nonuniform Type3 FontMatrix versus unscaled Tc. Glyph width500*.002*20=20; Tc8 gives28 advance. Zero-Tc, explicit Tm and flat controls are not extra cases.')
 ob=(json.dumps(oracle,indent=2)+'\n').encode();cs=(P/'author-template.cs.txt').read_text()
 for var,b in [('Pdf',pdf),('Oracle',ob)]:
  cs=re.sub(r'(private const string '+var+r' = ")[^"]*(";)',lambda m:m[1]+base64.b64encode(b).decode()+m[2],cs)
  cs=re.sub(r'(Decode\('+var+r', ")[^"]*("\))',lambda m:m[1]+H(b)+m[2],cs)
 visits=sum(r['rect'][2]*r['rect'][3] for r in regions);cs=re.sub(r'int expectedVisits = \d+;',f'int expectedVisits = {visits};',cs)
 return pdf,ob,cs.encode(),dict(objects=7,offsets=offsets,startxref=xref,maximum_line_bytes=max(map(len,pdf.splitlines())),regions=len(regions),pixel_visits_72=visits)
if __name__=='__main__':
 pb,ob,cs,proof=generate()
 for n,b in [('original.pdf',pb),('oracle.json',ob),('Type3FontMatrixCharacterSpacingTests.cs',cs)]:(P/n).write_bytes(b)
 print(json.dumps(dict(status='Generation only; no render/compile claim',files=[dict(name=n,bytes=len(b),sha256=H(b)) for n,b in [('original.pdf',pb),('oracle.json',ob),('Type3FontMatrixCharacterSpacingTests.cs',cs)]],structure=proof)))
