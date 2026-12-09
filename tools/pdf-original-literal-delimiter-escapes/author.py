# SPDX-License-Identifier: MIT
from pathlib import Path
import base64,hashlib,json
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:(json.dumps(x,indent=2)+'\n').encode()
slug='literal-delimiter-escapes'; W,HT=640,144;Y=48;bases=[16,176,336,496]
# Original geometric glyphs, not borrowed font outlines. Coordinates at size32.
shapes={40:[[0,0,8,32],[8,0,8,8],[8,24,8,8]],92:[[0,24,8,8],[8,8,8,16],[16,0,8,8]],41:[[16,0,8,32],[8,0,8,8],[8,24,8,8]]}
expected=[40,92,41]
literal=b'('+b'\\('+b'\\\\'+b'\\)'+b')'
assert literal.hex()=='285c285c5c5c2929'
content=b'0 g\n'
for base,value in zip(bases[:3],[literal,b'<285c29>',b'(ABC)']):
 content+=f'BT /F 32 Tf 0 Tc 0 Tw 100 Tz 0 Ts 0 Tr 1 0 0 1 {base} {Y} Tm '.encode()+value+b' Tj ET\n'
flat=[]
for k,c in enumerate(expected):
 for x,y,w,h in shapes[c]:flat.append([bases[3]+32*k+x,Y+y,w,h])
content+=''.join(f'{x} {y} {w} {h} re f\n' for x,y,w,h in flat).encode()+b'16 120 24 8 re f\n'
def stream(b):return b'<< /Length '+str(len(b)).encode()+b' >>\nstream\n'+b+b'endstream'
objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {W} {HT}] /CropBox [0 0 {W} {HT}] /Resources << /Font << /F 5 0 R >> >> /Contents 4 0 R >>'.encode(),stream(content),('<< /Type /Font /Subtype /Type3 /FontBBox [0 0 750 1000] /FontMatrix [.001 0 0 .001 0 0] /CharProcs << /left 6 0 R /slash 7 0 R /right 8 0 R >> /Encoding << /Type /Encoding /Differences [40 /left /right 65 /left /slash /right 92 /slash] >> /FirstChar 40 /LastChar 92 /Widths ['+' '.join(['1000']*53)+'] /Resources << >> >>').encode()]
for c in expected:
 rs=shapes[c];x0=min(r[0] for r in rs)*1000//32;y0=min(r[1] for r in rs)*1000//32;x1=max(r[0]+r[2] for r in rs)*1000//32;y1=max(r[1]+r[3] for r in rs)*1000//32
 g=f'1000 0 {x0} {y0} {x1} {y1} d1\n'+''.join(f'{x*1000//32} {y*1000//32} {w*1000//32} {h*1000//32} re f\n' for x,y,w,h in rs)
 objects.append(stream(g.encode()))
pdf=b'%PDF-1.7\n';offsets=[]
for i,o in enumerate(objects,1):offsets.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+o+b'\nendobj\n'
xref=len(pdf);pdf+=b'xref\n0 9\n0000000000 65535 f \n'+b''.join(f'{o:010} 00000 n \n'.encode() for o in offsets)+f'trailer\n<< /Size 9 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode()
regions=[]
def add(n,r,c):regions.append(dict(name=n,rect=r,rgb=[c]*3))
for label,base in zip(['escaped','hex','aliases','flat'],bases):
 for k,c in enumerate(expected):
  for j,(x,y,w,h) in enumerate(shapes[c]):add(f'{label}-glyph{k}-ink{j}',[base+32*k+x+2,Y+y+2,w-4,h-4],0)
  add(f'{label}-glyph{k}-cell-gap',[base+32*k+26,Y+2,4,28],255)
 for name,r in [('left-counter',[10,10,4,12]),('slash-low-left',[34,2,4,12]),('slash-high-right',[50,18,4,12]),('right-counter',[74,10,4,12]),('after-three',[98,2,24,28]),('below',[2,-12,120,8]),('above',[2,36,120,8])]:add(label+'-'+name,[base+r[0],Y+r[1],r[2],r[3]],255)
add('orientation-black',[20,122,16,4],0);add('paper-top',[48,120,576,16],255);add('paper-bottom',[8,8,624,24],255)
visits=sum(r['rect'][2]*r['rect'][3] for r in regions)
# Independent analytic glyph enumeration evaluates bad decoding without creating malformed PDFs.
def paint(seq,x,y):return any(16+32*k+a<=x<16+32*k+a+w and Y+b<=y<Y+b+h for k,c in enumerate(seq) for a,b,w,h in shapes[c])
models={}
for name,seq in {'backslash-glyph-dropped':[40,41],'escape-prefixes-kept':[92,40,92,92,92,41],'closing-parenthesis-dropped':[40,92]}.items():
 wrong=0
 for r in regions:
  if not r['name'].startswith('escaped-'):continue
  x,y,w,h=r['rect'];want=r['rgb'][0]
  wrong+=sum((0 if paint(seq,xx,yy) else 255)!=want for xx in range(x,x+w) for yy in range(y,y+h))
 assert wrong>0;models[name]=dict(decoded_codes=seq,wrong72=wrong,wrong144=wrong*4)
# Every declared guard is internally consistent with independently enumerated flat geometry.
for r in regions:
 x,y,w,h=r['rect'];assert x>=0 and y>=0 and x+w<=W and y+h<=HT
 for xx in range(x,x+w):
  for yy in range(y,y+h):
   ink=any(b+32*k+a<=xx<b+32*k+a+rw and Y+v<=yy<Y+v+rh for b in bases for k,c in enumerate(expected) for a,v,rw,rh in shapes[c]) or (16<=xx<40 and 120<=yy<128)
   assert (0 if ink else 255)==r['rgb'][0],r['name']
oracle=J(dict(schema_version=1,id=slug,width=W,height=HT,page=0,dpis=[72,144],coordinates='PDF bottom-left half-open integer guards; opaque interiors only',regions=regions,visits72=visits,models=models,scope='Named delimiter/backslash escapes reach exactly codes40,92,41; no balanced-parenthesis, octal, continuation or lexer-arithmetic credit.'))
manifest=J(dict(schema_version=1,batch='ISO-LITERAL-DELIMITER-ESCAPES-01',cases=[dict(id=slug,file='original.pdf',sha256=H(pdf),page=0,dpis=[72,144],width=W,height=HT,user_unit=1,license='MIT')]))
model=J(dict(literal_token_hex=literal.hex(),decoded_codes=expected,decoded_hex=bytes(expected).hex(),glyph_shapes_at32=shapes,bases=bases,y=Y,width=W,height=HT,objects=8,streams=4,xref_offsets=offsets,startxref=xref,regions=len(regions),visits72=visits,visits144=visits*4,models=models,status='Analytic original before native captures'))
t=(P/'author-template.cs.txt').read_text();vals={'@@PDF@@':base64.b64encode(pdf).decode(),'@@ORACLE@@':base64.b64encode(oracle).decode(),'@@PDF_HASH@@':H(pdf),'@@ORACLE_HASH@@':H(oracle),'@@VISITS@@':str(visits)}
for a,b in vals.items():t=t.replace(a,b)
assert '@@' not in t
for n,b in [('original.pdf',pdf),('oracle.json',oracle),('manifest.json',manifest),('model-proof.json',model),('LiteralDelimiterEscapePaintTests.cs',t.encode())]:(P/n).write_bytes(b)
print(json.dumps(dict(pdf_bytes=len(pdf),pdf_sha256=H(pdf),test_sha256=H(t.encode()),guards=len(regions),visits72=visits,models=models)))
