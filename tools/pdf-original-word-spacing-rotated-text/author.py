# SPDX-License-Identifier: MIT
# Original ordinary horizontal text rotated by Tm; unscaled word spacing.
from pathlib import Path
import json,base64,hashlib,re
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def inside(x,y,r):return r[0]<x<r[0]+r[2] and r[1]<y<r[1]+r[3]
def glyph(origin):
 x,y=origin;return [[x-24,y,24,4],[x-4,y,4,16]]
def stream(s):return f'<< /Length {len(s.encode())} >>\nstream\n{s}\nendstream'
def generate():
 labels=['subject','zero-Tw-control','positioned-control','flat-control'];content=['1 g 0 0 512 112 re f'];regions=[]
 for panel,label in enumerate(labels):
  dx=128*panel;origins=[(64,16),(64,40 if panel==1 else 48)]
  if label=='flat-control':
   for ox,oy in origins:
    for x,y,w,h in glyph((dx+ox,oy)):content.append(f'0 g {x} {y} {w} {h} re f')
  elif label=='positioned-control':content.append(f'0 g BT /F 32 Tf 0 Tc 0 Tw 100 Tz 0 Ts 0 Tr 0 1 -1 0 {dx+64} 16 Tm (A) Tj 0 1 -1 0 {dx+64} 48 Tm (A) Tj ET')
  else:content.append(f'0 g BT /F 32 Tf 0 Tc {0 if panel==1 else 8} Tw 100 Tz 0 Ts 0 Tr 0 1 -1 0 {dx+64} 16 Tm (A A) Tj ET')
  shapes=[r for o in origins for r in glyph(o)]
  for x in [42,54,61,69,77]:
   for y in [17,25,33,41,49,57,65,73]:
    colors={0 if any(inside(xx+.25,yy+.25,r) for r in shapes) else 255 for xx in range(x,x+2) for yy in range(y,y+2)};assert len(colors)==1
    regions.append(dict(id=label+f'/sample-{x}-{y}',rect=[dx+x,y,2,2],rgb=[colors.pop()]*3))
  for n,r in [('left-paper',[8,8,8,80]),('right-paper',[112,8,8,80]),('above',[24,88,80,8]),('below',[24,4,80,4])]:regions.append(dict(id=label+'/'+n,rect=[dx+r[0],*r[1:]],rgb=[255]*3))
 content.append('0 g 500 96 4 4 re f')
 for n,r in [('bottom-left',[4,4,8,4]),('bottom-right',[488,4,8,4]),('top-left',[4,104,8,4]),('top-right',[488,104,8,4])]:regions.append(dict(id='page/'+n,rect=r,rgb=[255]*3))
 regions.append(dict(id='page/orientation',rect=[501,97,2,2],rgb=[0]*3))
 widths=' '.join(map(str,[250]+[0]*32+[500]))
 objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 512 112] /CropBox [0 0 512 112]\n/Resources << /Font << /F 5 0 R >> >> /Contents 4 0 R >>',stream('\n'.join(content)+'\n'),'<< /Type /Font /Subtype /Type3 /FontBBox [0 0 500 750]\n/FontMatrix [.001 0 0 .001 0 0] /CharProcs << /mark 6 0 R /space 7 0 R >>\n/Encoding << /Type /Encoding /Differences [32 /space 65 /mark] >>\n/FirstChar 32 /LastChar 65 /Widths 8 0 R /Resources << >> >>',stream('500 0 0 0 500 750 d1\n0 0 125 750 re f\n0 0 500 125 re f\n'),stream('250 0 0 0 0 0 d1\n'),'['+widths+']']
 text='%PDF-1.7\n% Original MIT rotated horizontal word-spacing witness\n';offsets=[]
 for i,obj in enumerate(objects,1):offsets.append(len(text));text+=f'{i} 0 obj\n{obj}\nendobj\n'
 xref=len(text);text+='xref\n0 9\n0000000000 65535 f \n'+''.join(f'{x:010d} 00000 n \n' for x in offsets)+f'trailer\n<< /Size 9 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n';pb=text.encode('ascii')
 for i,o in enumerate(offsets,1):assert pb[o:].startswith(f'{i} 0 obj\n'.encode())
 assert pb[xref:].startswith(b'xref\n') and max(map(len,pb.splitlines()))<=255
 for m in re.finditer(rb'/Length (\d+) >>\nstream\n(.*?)\nendstream',pb,re.S):assert int(m[1])==len(m[2])
 oracle=dict(id='ISO-WORD-SPACING-ROTATED-TEXT-01',license='MIT',width=512,height=112,coordinate_system='PDF points, bottom-left',tolerance=0,regions=regions,scope='Only horizontal word-spacing displacement mapped through rotated Tm. Single-byte code32 eligibility, font geometry and zeroTw are controls; not WMode1 or extraction.')
 ob=(json.dumps(oracle,indent=2)+'\n').encode();cs=(P/'author-template.cs.txt').read_text()
 for var,b in [('Pdf',pb),('Oracle',ob)]:
  cs=re.sub(r'(private const string '+var+r' = ")[^"]*(";)',lambda m:m[1]+base64.b64encode(b).decode()+m[2],cs)
  cs=re.sub(r'(Decode\('+var+r', ")[^"]*("\))',lambda m:m[1]+H(b)+m[2],cs)
 visits=sum(r['rect'][2]*r['rect'][3] for r in regions);cs=re.sub(r'int expectedVisits = \d+;',f'int expectedVisits = {visits};',cs)
 return pb,ob,cs.encode(),dict(objects=8,offsets=offsets,startxref=xref,maximum_line_bytes=max(map(len,pb.splitlines())),regions=len(regions),pixel_visits_72=visits)
if __name__=='__main__':
 pb,ob,cs,structure=generate()
 for n,b in [('original.pdf',pb),('oracle.json',ob),('RotatedWordSpacingTests.cs',cs)]:(P/n).write_bytes(b)
 print(json.dumps(dict(status='Generation only',files=[dict(name=n,bytes=len(b),sha256=H(b)) for n,b in [('original.pdf',pb),('oracle.json',ob),('RotatedWordSpacingTests.cs',cs)]],structure=structure)))
