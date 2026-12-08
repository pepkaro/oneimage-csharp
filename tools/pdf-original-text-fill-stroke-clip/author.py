# SPDX-License-Identifier: MIT
# Original ordinary Tr6 fill/stroke and glyph-interior clip witness.
from pathlib import Path
import json,base64,hashlib,re
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
WHITE=[255,255,255];RED=[255,0,0];BLUE=[0,0,255];GREEN=[0,255,0]
PROBES=[('blue-core',[62,42,4,12]),('green-core',[54,42,4,12]),('green-inner-left',[49,42,2,12]),('red-outer-left',[45,42,2,12]),('red-outer-right',[73,42,2,12]),('red-inner-right',[69,42,2,12]),('red-outer-top',[54,65,4,2]),('red-outer-bottom',[54,29,4,2]),('red-inner-top-right',[62,61,4,2]),('red-inner-bottom-right',[62,33,4,2]),('green-inner-top-left',[54,61,4,2]),('green-inner-bottom-left',[54,33,4,2]),('red-bottom-left-corner',[45,29,2,2]),('red-top-right-corner',[73,65,2,2]),('outside-left-paint-guard',[34,42,4,12]),('outside-above-left-paint',[54,73,4,4]),('outside-below-left-paint',[54,21,4,4]),('exterior-right',[80,42,4,12]),('left-paper',[8,16,8,72]),('right-paper',[136,16,8,72]),('above',[24,96,112,4]),('below',[24,8,112,4])]
def inside(x,y,r):return r[0]<x<r[0]+r[2] and r[1]<y<r[1]+r[3]
def layers(panel):return [(RED,[44,28,32,40]),(BLUE,[52,36,16,24]),(GREEN,[32,20,28,60] if panel==3 else [48,32,12,32])]
def color(x,y,panel):
 c=WHITE
 for rgb,r in layers(panel):
  if inside(x,y,r):c=rgb
 return c
def stream(b,extra=''):
 if isinstance(b,str):b=b.encode('ascii')
 return f'<< /Length {len(b)} {extra} >>\nstream\n'.encode()+b+b'\nendstream'
def generate():
 fb=(P/'original-font.ttf').read_bytes();assert H(fb)=='f24cf6e412c758e3b3a3aba281c91b127d8fbcaf14b66601e7b4b1f9c8c32148'
 labels=['Tr6-subject','Tr2-explicit-clip','flat-control','Tr2-no-clip-negative'];content=['1 g 0 0 640 112 re f'];regions=[]
 for panel,label in enumerate(labels):
  dx=160*panel;content.append(f'q\n1 0 0 1 {dx} 0 cm')
  if panel==2:
   for rgb,r in layers(panel):content.append(' '.join(str(v//255) for v in rgb)+' rg '+' '.join(map(str,r))+' re f')
  else:
   content.append('0 0 1 rg 1 0 0 RG 8 w 0 J 0 j 10 M [] 0 d')
   content.append(f'BT /F 40 Tf 0 Tc 0 Tw 100 Tz 0 Ts {6 if panel==0 else 2} Tr\n1 0 0 1 48 32 Tm (A) Tj ET')
   if panel==1:content.append('48 32 24 32 re W n')
   content.append('0 1 0 rg 32 20 28 60 re f')
  content.append('Q')
  for name,r in PROBES:
   colors={tuple(color((xx+.5)/s,(yy+.5)/s,panel)) for s in [1,2] for xx in range(r[0]*s,(r[0]+r[2])*s) for yy in range(r[1]*s,(r[1]+r[3])*s)}
   assert len(colors)==1,name
   regions.append(dict(id=label+'/'+name,rect=[dx+r[0],*r[1:]],rgb=list(colors.pop())))
 content.append('0 g 624 96 8 8 re f')
 for name,r in [('bottom-left',[4,4,8,4]),('bottom-right',[620,4,8,4]),('top-left',[4,104,8,4]),('top-right',[620,106,8,4])]:regions.append(dict(id='page/'+name,rect=r,rgb=WHITE))
 regions.append(dict(id='page/orientation',rect=[626,98,4,4],rgb=[0,0,0]))
 widths=' '.join(map(str,[300]+[600]*33))
 objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 640 112] /CropBox [0 0 640 112]\n/Resources << /Font << /F 5 0 R >> >> /Contents 4 0 R >>',stream('\n'.join(content)+'\n'),b'<< /Type /Font /Subtype /TrueType /BaseFont /OriginalNoOutlineClip\n/FirstChar 32 /LastChar 65 /Widths 8 0 R /Encoding /WinAnsiEncoding /FontDescriptor 6 0 R >>',b'<< /Type /FontDescriptor /FontName /OriginalNoOutlineClip /Flags 32\n/FontBBox [0 0 600 800] /ItalicAngle 0 /Ascent 800 /Descent -200 /CapHeight 800 /StemV 80 /FontFile2 7 0 R >>',stream(fb,'/Length1 '+str(len(fb))),('['+widths+']').encode()]
 pb=b'%PDF-1.7\n% Original MIT Tr6 partial repaint witness\n';offsets=[]
 for i,obj in enumerate(objects,1):offsets.append(len(pb));pb+=f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n'
 xref=len(pb);pb+=b'xref\n0 9\n0000000000 65535 f \n'+''.join(f'{x:010d} 00000 n \n' for x in offsets).encode()+f'trailer\n<< /Size 9 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode()
 for i,off in enumerate(offsets,1):assert pb[off:].startswith(f'{i} 0 obj\n'.encode())
 assert pb[xref:].startswith(b'xref\n')
 for obj in objects:
  if b'\nstream\n' in obj:
   head,data=obj.split(b'\nstream\n',1);data=data[:-len(b'\nendstream')];assert int(re.search(rb'/Length (\d+)',head)[1])==len(data)
 assert max(map(len,('\n'.join(content)).splitlines()))<=255
 oracle=dict(id='ISO-TEXT-FILL-STROKE-CLIP-01',license='MIT',width=640,height=112,coordinate_system='PDF points, bottom-left',tolerance=0,regions=regions,scope='Tr6 fills and strokes before the ET glyph-interior clip; partial later paint preserves independent retained fill and exterior stroke. Tr2/explicit clip, flat layers and Tr2/no-clip are controls. No extraction or new font claim.')
 ob=(json.dumps(oracle,indent=2)+'\n').encode();cs=(P/'author-template.cs.txt').read_text()
 for var,b in [('Pdf',pb),('Oracle',ob)]:
  cs=re.sub(r'(private const string '+var+r' = ")[^"]*(";)',lambda m:m[1]+base64.b64encode(b).decode()+m[2],cs)
  cs=re.sub(r'(Decode\('+var+r', ")[^"]*("\))',lambda m:m[1]+H(b)+m[2],cs)
 visits=sum(r['rect'][2]*r['rect'][3] for r in regions);cs=re.sub(r'int expectedVisits = \d+;',f'int expectedVisits = {visits};',cs)
 return pb,ob,cs.encode(),dict(objects=8,offsets=offsets,startxref=xref,font_bytes=len(fb),font_sha256=H(fb),regions=len(regions),pixel_visits_72=visits)
if __name__=='__main__':
 pb,ob,cs,structure=generate()
 for n,b in [('original.pdf',pb),('oracle.json',ob),('FillStrokeTextClipTests.cs',cs)]:(P/n).write_bytes(b)
 print(json.dumps(dict(status='Generation only',files=[dict(name=n,bytes=len(b),sha256=H(b)) for n,b in [('original.pdf',pb),('oracle.json',ob),('FillStrokeTextClipTests.cs',cs)]],structure=structure)))
