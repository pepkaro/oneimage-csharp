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



ID='ISO-CID-OMITTED-DW2-RASTER-01';SLUG='cid-omitted-dw2';TEST='VerticalDefaultMetricsTests.cs';W,HT=512,256
from io import BytesIO
import fontTools
assert fontTools.__version__=='4.61.1'
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
fb=FontBuilder(1000,isTTF=True);order=['.notdef','square','upright'];fb.setupGlyphOrder(order);glyphs={}
for name,w,h in [('.notdef',200,200),('square',300,300),('upright',200,600)]:
 pen=TTGlyphPen(None);pen.moveTo((0,0));pen.lineTo((0,h));pen.lineTo((w,h));pen.lineTo((w,0));pen.closePath();glyphs[name]=pen.glyph()
fb.setupGlyf(glyphs);fb.setupHorizontalMetrics({'.notdef':(800,0),'square':(600,0),'upright':(800,0)});fb.setupHorizontalHeader(ascent=800,descent=0);fb.setupCharacterMap({65:'square',66:'upright'})
fb.setupNameTable(dict(familyName='OriginalDefaultVerticalMetrics',styleName='Regular',uniqueFontIdentifier='OriginalDefaultVerticalMetrics1.0',fullName='OriginalDefaultVerticalMetrics',psName='OriginalDefaultVerticalMetrics',version='Version 1.0',copyright='Original MIT geometric font 2026',licenseDescription='MIT License'))
fb.setupOS2(sTypoAscender=800,sTypoDescender=0,sTypoLineGap=0,usWinAscent=800,usWinDescent=0,fsType=0);fb.setupPost();fb.setupMaxp();fb.font['head'].created=2082844800;fb.font['head'].modified=2082844800;fb.font['head'].flags|=2;fb.font.recalcTimestamp=False
buf=BytesIO();fb.font.save(buf);font=buf.getvalue();f=TTFont(BytesIO(font),checkChecksums=2)
assert f['head'].unitsPerEm==1000 and f['OS/2'].fsType==0 and f['head'].flags&2
assert f.getBestCmap()=={65:'square',66:'upright'} and f['hmtx']['square']==(600,0) and f['hmtx']['upright']==(800,0)
for n,w,h in [('square',300,300),('upright',200,600)]:
 assert f['glyf'][n].numberOfContours==1 and list(f['glyf'][n].coordinates)==[(0,0),(0,h),(w,h),(w,0)]
p=P/'original-font.ttf'
if p.exists():assert p.read_bytes()==font
else:p.write_bytes(font)
SHAPES=[(57,174,15,15),(52,124,10,30),(57,74,15,15)]
def pixel(x,y,mode='correct'):
 if inside(x,y,(8,244,16,4)):return BLACK
 for panel in range(4):
  for row,(a,b,w,h) in enumerate(SHAPES):
   xx=a+128*panel;yy=b
   if panel==0:
    if mode=='wrong-vy800':yy+=4
    elif mode=='advance800':yy+=10*row
    elif mode=='zero-vx':xx+=(15 if row!=1 else 20)
    elif mode=='half-default-width-for-all':xx-=(5 if row!=1 else 0)
    elif mode=='horizontal-width-as-vertical-advance':yy+=[0,20,30][row]
   if inside(x,y,(xx,yy,w,h)):return BLACK
 return WHITE
models=['wrong-vy800','advance800','zero-vx','half-default-width-for-all','horizontal-width-as-vertical-advance']
def makeguards():
 for panel,label in enumerate(['omitted-DW2','explicit-default-DW2','horizontal-placement','flat-geometry']):
  for row,(a,b,w,h) in enumerate(SHAPES):
   x=a+128*panel
   for name,dy,hh in [('lower-interior',2,2),('upper-interior',h-4,2),('core',6,h-12),('above',h+2,2),('below',-6,2)]:
    guard(f'{label}/glyph{row}/{name}',(x+3,b+dy,w-6,hh))
   guard(f'{label}/glyph{row}/left-paper',(x-6,b+4,4,h-8))
   guard(f'{label}/glyph{row}/right-paper',(x+w+2,b+4,4,h-8))
 guard('orientation',(10,245,12,2));guard('marker-paper',(28,245,20,2))
content='0 g\nBT /Implicit 50 Tf 0 Tr 0 Tc 0 Tw 100 Tz 1 0 0 1 72 218 Tm <000100020001> Tj ET\nBT /Explicit 50 Tf 0 Tr 1 0 0 1 200 218 Tm <000100020001> Tj ET\nBT /Horizontal 50 Tf 0 Tr\n'
for row,(a,b,w,h) in enumerate(SHAPES):content+=f'1 0 0 1 {a+256} {b} Tm <{2 if row==1 else 1:04x}> Tj\n'
content+='ET\n'
for a,b,w,h in SHAPES:content+=f'{a+384} {b} {w} {h} re f\n'
content+='8 244 16 4 re f\n'
cidbase='/Type /Font /Subtype /CIDFontType2 /BaseFont /OriginalDefaultVerticalMetrics /CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> /FontDescriptor 10 0 R /CIDToGIDMap /Identity /DW 800 /W [1 [600 800]]'
objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 512 256] /CropBox [0 0 512 256] /Resources << /Font << /Implicit 5 0 R /Explicit 7 0 R /Horizontal 9 0 R >> >> /Contents 4 0 R >>',stream('',content),b'<< /Type /Font /Subtype /Type0 /BaseFont /OriginalDefaultVerticalMetrics /Encoding /Identity-V /DescendantFonts [6 0 R] >>',('<< '+cidbase+' >>').encode(),b'<< /Type /Font /Subtype /Type0 /BaseFont /OriginalDefaultVerticalMetrics /Encoding /Identity-V /DescendantFonts [8 0 R] >>',('<< '+cidbase+' /DW2 [880 -1000] >>').encode(),b'<< /Type /Font /Subtype /Type0 /BaseFont /OriginalDefaultVerticalMetrics /Encoding /Identity-H /DescendantFonts [8 0 R] >>',b'<< /Type /FontDescriptor /FontName /OriginalDefaultVerticalMetrics /Flags 4 /FontBBox [0 0 300 600] /ItalicAngle 0 /Ascent 800 /Descent 0 /CapHeight 600 /StemV 80 /FontFile2 11 0 R >>',stream('/Length1 '+str(len(font)),font)]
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
