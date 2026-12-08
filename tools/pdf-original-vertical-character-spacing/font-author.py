# SPDX-License-Identifier: MIT
# New original MIT outlines and PDF; no external fonts or fixture assets.
from pathlib import Path
from io import BytesIO
import fontTools,json,hashlib,base64,re
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
p=Path(__file__).resolve().parent;h=lambda b:hashlib.sha256(b).hexdigest();assert fontTools.__version__=='4.61.1'
ID='ISO-CID-VERTICAL-METRICS-01';W,H=432,160
order=['.notdef','upright','wide'];glyphs={}
for name,(w,hh) in zip(order,[(0,0),(200,300),(300,150)]):
 pen=TTGlyphPen(None)
 if w:pen.moveTo((0,0));pen.lineTo((w,0));pen.lineTo((w,hh));pen.lineTo((0,hh));pen.closePath()
 glyphs[name]=pen.glyph()
fb=FontBuilder(1000,isTTF=True);fb.setupGlyphOrder(order);fb.setupCharacterMap({0x41:'upright',0x42:'wide'});fb.setupGlyf(glyphs);fb.setupHorizontalMetrics({'.notdef':(600,0),'upright':(600,0),'wide':(800,0)});fb.setupHorizontalHeader(ascent=800,descent=-200);fb.setupNameTable(dict(familyName='OriginalVerticalCID',styleName='Regular',uniqueFontIdentifier='OriginalVerticalCID-2026',fullName='OriginalVerticalCID',psName='OriginalVerticalCID',version='Version 1.000'));fb.setupOS2(sTypoAscender=800,sTypoDescender=-200,usWinAscent=800,usWinDescent=200);fb.setupPost();fb.setupMaxp()
# PDF CIDFontType2 embeds no cmap; mappings are explicitly Identity CID->GID.
# vhea/vmtx are never used by PDF; the fixture supplies DW2 and W2 only.
del fb.font['cmap'];fb.font.recalcTimestamp=False;fb.font['head'].created=3786912000;fb.font['head'].modified=3786912000
b=BytesIO();fb.font.save(b);font=b.getvalue();(p/'original-font.ttf').write_bytes(font)
tt=TTFont(BytesIO(font));assert tt['maxp'].numGlyphs==3 and not any(n in tt for n in ['cmap','vhea','vmtx'])
content=b'''1 g 0 0 432 160 re f 0 g
BT /FV 40 Tf 1 0 0 1 72 132 Tm <000100020001> Tj ET
q 1 0 0 1 144 0 cm BT /FH 40 Tf 1 0 0 1 60 100 Tm <0001> Tj 1 0 0 1 68 72 Tm <0002> Tj 1 0 0 1 60 36 Tm <0001> Tj ET Q
q 1 0 0 1 288 0 cm 60 100 8 12 re f 68 72 12 6 re f 60 36 8 12 re f Q
'''
def stream(attrs,data):return f'<< {attrs} /Length {len(data)} >>\nstream\n'.encode()+data+b'\nendstream'
objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 432 160] /CropBox [0 0 432 160] /Resources << /Font << /FV 5 0 R /FH 6 0 R >> >> /Contents 4 0 R >>',stream('',content),b'<< /Type /Font /Subtype /Type0 /BaseFont /OriginalVerticalCID /Encoding /Identity-V /DescendantFonts [7 0 R] >>',b'<< /Type /Font /Subtype /Type0 /BaseFont /OriginalVerticalCID /Encoding /Identity-H /DescendantFonts [7 0 R] >>',b'<< /Type /Font /Subtype /CIDFontType2 /BaseFont /OriginalVerticalCID /CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> /FontDescriptor 8 0 R /CIDToGIDMap /Identity /DW 600 /W [1 [600 800]] /DW2 [800 -1000] /W2 [2 [-600 100 500]] >>',b'<< /Type /FontDescriptor /FontName /OriginalVerticalCID /Flags 4 /FontBBox [0 0 300 300] /ItalicAngle 0 /Ascent 800 /Descent -200 /CapHeight 700 /StemV 80 /FontFile2 9 0 R >>',stream(f'/Length1 {len(font)}',font)]
pdf=bytearray(b'%PDF-1.7\n% Original MIT CID vertical metrics geometry\n');offs=[]
for i,o in enumerate(objs,1):offs.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+o+b'\nendobj\n'
x=len(pdf);pdf+=b'xref\n0 10\n0000000000 65535 f \n'
for off in offs:pdf+=f'{off:010d} 00000 n \n'.encode()
pdf+=f'trailer\n<< /Size 10 /Root 1 0 R >>\nstartxref\n{x}\n%%EOF\n'.encode();(p/'original.pdf').write_bytes(pdf)
# Literal origin oracle: O=(72,132),(72,92),(72,68); horizontal origin=O-40*v.
correct=[(60,100,8,12),(68,72,12,6),(60,36,8,12)]
local=[('default-first',[62,102,4,8],0),('override-second',[70,74,8,2],0),('after-override',[62,38,4,8],0),('wrong-default-position',[58,62,8,2],255),('wrong-default-advance',[62,22,4,8],255),('wrong-half-width-x',[58,74,8,2],255),('unshifted-first',[74,134,4,8],255),('unshifted-second',[74,94,4,2],255),('left-white',[32,32,8,96],255),('right-white',[100,32,8,96],255),('above-white',[60,148,24,6],255),('below-white',[60,4,24,6],255)]
regions=[]
for i,name in enumerate(['vertical','explicit-horizontal-control','flat-control']):
 for n,r,v in local:regions.append(dict(id=name+'/'+n,rect=[144*i+r[0],*r[1:]],rgb=[v]*3))
models={'literal-correct':correct,'ignore-W2':[(60,100,8,12),(56,60,12,6),(60,20,8,12)],'ignore-position-vectors':[(72,132,8,12),(72,92,12,6),(72,68,8,12)],'use-half-width-for-override-x':[(60,100,8,12),(56,72,12,6),(60,36,8,12)],'ignore-override-advance':[(60,100,8,12),(68,72,12,6),(60,20,8,12)]};checks=[]
for name,rects in models.items():
 counts=[]
 for s in [1,2]:
  wrong=0
  for r in regions:
   if not r['id'].startswith('vertical/'):continue
   x,y,w,hh=r['rect']
   for yy in range(y*s,(y+hh)*s):
    for xx in range(x*s,(x+w)*s):
     px,py=(xx+.5)/s,(yy+.5)/s;black=any(a<=px<a+c and b<=py<b+d for a,b,c,d in rects);wrong+=([0,0,0] if black else [255,255,255])!=r['rgb']
  counts.append(wrong)
 if name=='literal-correct':assert counts==[0,0]
 else:assert min(counts)>0;checks.append(dict(model=name,scope='vertical panel only',wrong_pixel_visits_72_144=counts))
visits=sum(r['rect'][2]*r['rect'][3] for r in regions);o=dict(id=ID,width=W,height=H,coordinate_system='PDF bottom-left x,y,width,height; exact interior black/white only',origins_vertical=[[72,132],[72,92],[72,68]],paint_rectangles=correct,metrics=dict(font_size=40,CID1=dict(width=600,v=[300,800],w1=[0,-1000]),CID2=dict(width=800,v=[100,500],w1=[0,-600])),regions=regions,tolerance=0,visits_72=visits,models=checks,contract='Vertical DW2/W2 origin and advance geometry, separately from existing semantic font metrics and reading order.')
(p/'oracle.json').write_text(json.dumps(o,indent=2)+'\n');ob=(p/'oracle.json').read_bytes();(p/'manifest.json').write_text(json.dumps(dict(cases=[dict(id=ID,file='original.pdf',sha256=h(pdf),dpis=[72,144],license='MIT',annotations='none',user_unit=1)]),indent=2)+'\n');(p/'font-provenance.json').write_text(json.dumps(dict(license='MIT',origin='All glyph outlines, metrics and names authored here; no borrowed fonts',fonttools=fontTools.__version__,font_sha256=h(font),font_bytes=len(font),tables=sorted(tt.keys()),glyph_order=order,units_per_em=1000,cid_embedding='No cmap/vhea/vmtx; PDF supplies explicit CIDToGIDMap and vertical metrics'),indent=2)+'\n')
t=(p/'author-template.cs.txt').read_text().replace('CalculatorShadingBranchTests','VerticalCidMetricsTests').replace('CalculatorBranchesMatchStitchingAndFlatBands','VerticalMetricsMatchExplicitOriginsAndFlatPaths').replace('672 * scale','432 * scale').replace('128 * scale','160 * scale').replace('29184',str(visits)).replace('calculator-shading-branches','vertical-cid-metrics').replace('Trait("Section", "7.10.5")','Trait("Section", "9.7.4.3")');t=t.replace('// ISO 32000-1:2008 7.10.5 and 8.7.4.5.3: calculator branches control axial shading paint.','// ISO 32000-1:2008 9.7.4.3: CID vertical origin vectors and displacement follow DW2/W2.')
for var,data in [('Pdf',pdf),('Oracle',ob)]:
 t=re.sub(r'private const string '+var+r' = "[^"]*";',f'private const string {var} = "{base64.b64encode(data).decode()}";',t);t=re.sub(r'Decode\('+var+r', "[^"]*"\)',f'Decode({var}, "{h(data)}")',t)
(p/'VerticalCidMetricsTests.cs').write_text(t);print(json.dumps(dict(id=ID,pdf_bytes=len(pdf),pdf_sha256=h(pdf),font_sha256=h(font),oracle_sha256=h(ob),source_sha256=h(t.encode()),regions=len(regions),visits_72_144=[visits,4*visits],models=checks),indent=2))
