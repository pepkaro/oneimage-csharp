# SPDX-License-Identifier: MIT
"""Original bounded conforming PDF with independently specified flat guards."""
from pathlib import Path
import json,hashlib,base64
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:(json.dumps(x,indent=2)+'\n').encode()
BLACK=[0,0,0];WHITE=[255,255,255]
def inside(x,y,r):
 a,b,w,h=r
 return a<=x<a+w and b<=y<b+h
def stream(meta,b):
 if isinstance(b,str):b=b.encode()
 return ('<< '+meta+' /Length '+str(len(b))+' >>\nstream\n').encode()+b+b'\nendstream'
def build(objects):
 pdf=b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n';offsets=[]
 for i,obj in enumerate(objects,1):
  offsets.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n'
 start=len(pdf);size=len(objects)+1
 pdf+=f'xref\n0 {size}\n0000000000 65535 f \n'.encode()+b''.join(f'{v:010} 00000 n \n'.encode() for v in offsets)+f'trailer\n<< /Size {size} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode()
 return pdf,offsets,start

from io import BytesIO
import fontTools
assert fontTools.__version__=='4.61.1'
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
ID='ISO-TRUETYPE-NEGATIVE-BEARING-01';SLUG='truetype-negative-bearing';TEST='TrueTypeNegativeBearingTests.cs';W,HT=240,184
fb=FontBuilder(1000,isTTF=True);order=['.notdef','positive','negative'];fb.setupGlyphOrder(order)
glyphs={}
for name,lo,hi in [('.notdef',0,400),('positive',200,600),('negative',-200,200)]:
 pen=TTGlyphPen(None);pen.moveTo((lo,0));pen.lineTo((lo,600));pen.lineTo((hi,600));pen.lineTo((hi,0));pen.closePath();glyphs[name]=pen.glyph()
fb.setupGlyf(glyphs)
fb.setupHorizontalMetrics({'.notdef':(1000,0),'positive':(1000,200),'negative':(1000,-200)})
fb.setupHorizontalHeader(ascent=800,descent=0)
fb.setupCharacterMap({65:'positive',66:'negative'})
fb.setupNameTable(dict(familyName='OriginalBearingRects',styleName='Regular',uniqueFontIdentifier='OriginalBearingRects1.0',fullName='OriginalBearingRects',psName='OriginalBearingRects',version='Version 1.0',copyright='Original MIT geometric font 2026',licenseDescription='MIT License'))
fb.setupOS2(sTypoAscender=800,sTypoDescender=0,sTypoLineGap=0,usWinAscent=800,usWinDescent=0,fsType=0)
fb.setupPost();fb.setupMaxp();fb.font['head'].created=2082844800;fb.font['head'].modified=2082844800;fb.font['head'].flags|=2;fb.font.recalcTimestamp=False
buf=BytesIO();fb.font.save(buf);font=buf.getvalue()
f=TTFont(BytesIO(font),checkChecksums=2)
assert f['head'].unitsPerEm==1000 and f['OS/2'].fsType==0 and f['head'].flags&2
for name,lo,hi in [('positive',200,600),('negative',-200,200)]:
 assert f['hmtx'][name]==(1000,lo) and f['glyf'][name].xMin==lo and f['glyf'][name].xMax==hi and f['glyf'][name].numberOfContours==1
assert f.getBestCmap()[65]=='positive' and f.getBestCmap()[66]=='negative'
fp=P/'original-font.ttf'
if fp.exists():assert fp.read_bytes()==font
else:fp.write_bytes(font)
ORIGINS=[24,74,124,174];INKS=[34,64,134,164]
assert INKS==[o+(10 if i%2==0 else -10) for i,o in enumerate(ORIGINS)]
def pixel(x,y,mode='correct'):
 if inside(x,y,(8,174,16,4)):return BLACK
 for base in [24,74,124]:
  for i,ink in enumerate(INKS):
   if base in [74,124]:
    origin=24+20*i if base==124 and mode=='advance-by-ink-width' else ORIGINS[i]
    bearing=10 if i%2==0 else -10
    if mode=='normalize-ink-to-origin':bearing=0
    if mode=='clamp-negative-bearing':bearing=max(0,bearing)
    if mode=='double-bearing':bearing*=2
    ink=origin+bearing
   if inside(x,y,(ink,base,20,30)):return BLACK
 return WHITE
models=['normalize-ink-to-origin','clamp-negative-bearing','advance-by-ink-width','double-bearing']
def makeguards():
 for base,label in [(124,'ordinary-Tj'),(74,'explicit-Tm'),(24,'flat-control')]:
  for i,(origin,ink) in enumerate(zip(ORIGINS,INKS)):
   guard(f'{label}/glyph{i}/ink-before-or-left',(ink+3,base+5,6,20))
   guard(f'{label}/glyph{i}/ink-right',(ink+11,base+5,6,20))
   gap=origin+2 if i%2==0 else origin+12
   guard(f'{label}/glyph{i}/bearing-gap',(gap,base+5,4,20))
 guard('outside-all',(216,24,8,130));guard('orientation',(10,175,12,2));guard('marker-paper',(28,175,20,2))
content='0 g\nBT /F1 50 Tf 0 Tr 0 Tc 0 Tw 100 Tz 1 0 0 1 24 124 Tm (ABAB) Tj ET\nBT /F1 50 Tf 0 Tr\n'
for i,x in enumerate(ORIGINS):content+=f'1 0 0 1 {x} 74 Tm ({"A" if i%2==0 else "B"}) Tj\n'
content+='ET\n'
for x in INKS:content+=f'{x} 24 20 30 re f\n'
content+='8 174 16 4 re f\n'
objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 240 184] /CropBox [0 0 240 184] /Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>',stream('',content),b'<< /Type /Font /Subtype /TrueType /BaseFont /OriginalBearingRects /FirstChar 65 /LastChar 66 /Widths [1000 1000] /Encoding /WinAnsiEncoding /FontDescriptor 6 0 R >>',b'<< /Type /FontDescriptor /FontName /OriginalBearingRects /Flags 32 /FontBBox [-200 0 600 600] /ItalicAngle 0 /Ascent 800 /Descent 0 /CapHeight 600 /StemV 80 /FontFile2 7 0 R >>',stream('/Length1 '+str(len(font)),font)]
stream_lengths=[len(content.encode()),len(font)]

regions=[]
def guard(name,r):
 x,y,w,h=r;values={tuple(pixel(a+.5,b+.5)) for b in range(y,y+h) for a in range(x,x+w)}
 assert len(values)==1,(name,values)
 assert {tuple(pixel((a+.5)/2,(b+.5)/2)) for b in range(y*2,(y+h)*2) for a in range(x*2,(x+w)*2)}==values,(name,'144DPIguard')
 regions.append(dict(name=name,rect=list(r),rgb=list(values.pop())))
makeguards()
visits=sum(v['rect'][2]*v['rect'][3] for v in regions);proof={}
for mode in models:
 wrong=sum(pixel(x+.5,y+.5,mode)!=r['rgb'] for r in regions for y in range(r['rect'][1],r['rect'][1]+r['rect'][3]) for x in range(r['rect'][0],r['rect'][0]+r['rect'][2]))
 assert wrong>0,mode
 proof[mode]=dict(wrong72=wrong,wrong144=wrong*4)
oracle=J(dict(id=ID,license='MIT',width=W,height=HT,dpis=[72,144],tolerance=0,coordinates='PDF bottom-left; half-open integer guards inset from all edges',regions=regions))
pdf,offsets,start=build(objects)
t=(P/'author-template.cs.txt').read_text()
for a,b in {'@@PDF@@':base64.b64encode(pdf).decode(),'@@ORACLE@@':base64.b64encode(oracle).decode(),'@@PDF_HASH@@':H(pdf),'@@ORACLE_HASH@@':H(oracle),'@@VISITS@@':str(visits)}.items():t=t.replace(a,b)
assert '@@' not in t
outputs={'original.pdf':pdf,'oracle.json':oracle,TEST:t.encode(),'manifest.json':J(dict(schema_version=1,cases=[dict(id=SLUG,file='original.pdf',sha256=H(pdf),page=0,dpis=[72,144],width=W,height=HT,user_unit=1,license='MIT')])),'model-proof.json':J(dict(guards=len(regions),visits72=visits,visits144=visits*4,wrong_models=proof,xref_offsets=offsets,startxref=start,streams=stream_lengths,ordinary_conforming=True,new_decoder_credit=0))}
for n,b in outputs.items():
 q=P/n
 if q.exists():assert q.read_bytes()==b,n
 else:q.write_bytes(b)
print(json.dumps(dict(pdf_bytes=len(pdf),pdf_sha256=H(pdf),oracle_sha256=H(oracle),test_sha256=H(t.encode()),guards=len(regions),visits72=visits,wrong_models=proof),indent=2))
