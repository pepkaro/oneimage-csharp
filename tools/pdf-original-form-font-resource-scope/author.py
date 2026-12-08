# SPDX-License-Identifier: MIT
from pathlib import Path
import json,base64,hashlib,re
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
KINDS=['A','B','A','C'];ORIGINS=[16,104,192,280]
FLAT={'A':[[0,0,4,24],[0,0,16,4]],'B':[[0,20,24,4],[20,0,4,24]],'C':[[8,0,4,24],[0,8,24,4]]}
def stream(s,extra=''):return f'<< {extra} /Length {len(s.encode())} >>\nstream\n{s}\nendstream'
def inside(x,y,r):return r[0]<x<r[0]+r[2] and r[1]<y<r[1]+r[3]
def generate():
 content=['1 g 0 0 1152 96 re f'];regions=[]
 for i,name in enumerate(['FA','FB','FA']):content.append(f'q 1 0 0 1 {i*88} 0 cm /{name} Do Q')
 def show(font,x):return f'0 g BT /{font} 32 Tf 0 Tc 0 Tw 100 Tz 0 Ts 0 Tr 1 0 0 1 {x} 32 Tm (A) Tj ET'
 content.append(show('Glyph',280))
 for font,x in zip(['AFont','BFont','AFont','CFont'],ORIGINS):content.append(show(font,384+x))
 for kind,x in zip(KINDS,ORIGINS):
  for a,b,w,hh in FLAT[kind]:content.append(f'0 g {768+x+a} {32+b} {w} {hh} re f')
 probes=[('left-stem',[1,14,2,4]),('low-foot',[5,1,2,2]),('high-bar',[14,21,4,2]),('right-stem',[21,14,2,4]),('centre-stem',[9,14,2,4]),('middle-cross',[5,9,2,2]),('counter',[14,14,4,4]),('left-paper',[-8,0,4,24]),('below',[0,-8,24,4]),('above',[0,28,24,4]),('right-paper',[28,0,4,24])]
 for panel,label in enumerate(['subject','explicit-font-control','flat-control']):
  for i,(kind,x) in enumerate(zip(KINDS,ORIGINS)):
   for name,(a,b,w,hh) in probes:
    values={0 if any(inside(xx+.25,yy+.25,r) for r in FLAT[kind]) else 255 for xx in range(a,a+w) for yy in range(b,b+hh)};assert len(values)==1
    color=values.pop();regions.append(dict(id=f'{label}/glyph{i}-{kind}/'+name,rect=[panel*384+x+a,32+b,w,hh],rgb=[color]*3))
 content.append('0 g 1140 80 4 4 re f')
 for n,r in [('bottom-left',[4,4,8,4]),('bottom-right',[1128,4,8,4]),('top-left',[4,88,8,4]),('top-right',[1128,88,8,4])]:regions.append(dict(id='page/'+n,rect=r,rgb=[255]*3))
 regions.append(dict(id='page/orientation',rect=[1141,81,2,2],rgb=[0]*3))
 def font(bbox,proc):return f'<< /Type /Font /Subtype /Type3 /FontBBox [0 0 {bbox} 750]\n/FontMatrix [.001 0 0 .001 0 0] /CharProcs << /originalMark {proc} 0 R >>\n/Encoding << /Type /Encoding /Differences [65 /originalMark] >>\n/FirstChar 65 /LastChar 65 /Widths 13 0 R /Resources << >> >>'
 body=show('Glyph',16)+'\n'
 def form(ref):return stream(body,f'/Type /XObject /Subtype /Form /FormType 1 /BBox [0 0 80 80]\n/Matrix [1 0 0 1 0 0] /Resources << /Font << /Glyph {ref} 0 R >> >>')
 objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 1152 96] /CropBox [0 0 1152 96]\n/Resources << /Font << /Glyph 9 0 R /AFont 7 0 R /BFont 8 0 R /CFont 9 0 R >>\n/XObject << /FA 5 0 R /FB 6 0 R >> >> /Contents 4 0 R >>',stream('\n'.join(content)+'\n'),form(7),form(8),font(500,10),font(750,11),font(750,12),stream('1000 0 0 0 500 750 d1\n0 0 125 750 re f\n0 0 500 125 re f\n'),stream('1000 0 0 0 750 750 d1\n0 625 750 125 re f\n625 0 125 750 re f\n'),stream('1000 0 0 0 750 750 d1\n250 0 125 750 re f\n0 250 750 125 re f\n'),'[1000]']
 text='%PDF-1.7\n% Original MIT sibling Form Font-name binding witness\n';offsets=[]
 for i,obj in enumerate(objects,1):offsets.append(len(text));text+=f'{i} 0 obj\n{obj}\nendobj\n'
 xref=len(text);text+='xref\n0 14\n0000000000 65535 f \n'+''.join(f'{o:010d} 00000 n \n' for o in offsets)+f'trailer\n<< /Size 14 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n';pb=text.encode('ascii')
 for i,o in enumerate(offsets,1):assert pb[o:].startswith(f'{i} 0 obj\n'.encode())
 assert pb[xref:].startswith(b'xref\n') and max(map(len,pb.splitlines()))<=255
 for m in re.finditer(rb'/Length (\d+) >>\nstream\n(.*?)\nendstream',pb,re.S):assert int(m[1])==len(m[2])
 oracle=dict(id='ISO-FORM-FONT-RESOURCE-SCOPE-01',license='MIT',width=1152,height=96,coordinate_system='PDF points, bottom-left',tolerance=0,regions=regions,scope='Only same Font name in two independent Form resource dictionaries and page. A-B-A-C paint sequence; explicit Tf everywhere. No caller-font restoration, cache execution-count or extraction contract.')
 ob=(json.dumps(oracle,indent=2)+'\n').encode();cs=(P/'author-template.cs.txt').read_text()
 for var,b in [('Pdf',pb),('Oracle',ob)]:
  cs=re.sub(r'(private const string '+var+r' = ")[^"]*(";)',lambda m:m[1]+base64.b64encode(b).decode()+m[2],cs)
  cs=re.sub(r'(Decode\('+var+r', ")[^"]*("\))',lambda m:m[1]+H(b)+m[2],cs)
 visits=sum(r['rect'][2]*r['rect'][3] for r in regions);cs=re.sub(r'int expectedVisits = \d+;',f'int expectedVisits = {visits};',cs)
 return pb,ob,cs.encode(),dict(objects=13,offsets=offsets,startxref=xref,maximum_line_bytes=max(map(len,pb.splitlines())),regions=len(regions),pixel_visits_72=visits,form_streams_identical=True)
if __name__=='__main__':
 pb,ob,cs,structure=generate()
 for n,b in [('original.pdf',pb),('oracle.json',ob),('FormFontResourceScopeTests.cs',cs)]:(P/n).write_bytes(b)
 print(json.dumps(dict(status='Generation only',files=[dict(name=n,bytes=len(b),sha256=H(b)) for n,b in [('original.pdf',pb),('oracle.json',ob),('FormFontResourceScopeTests.cs',cs)]],structure=structure)))
