# SPDX-License-Identifier: MIT
# Independent original normal-scale vertical TJ fixture; existing MIT font is an exact input.
from pathlib import Path
import json,hashlib,base64,re
p=Path(__file__).resolve().parent;h=lambda b:hashlib.sha256(b).hexdigest();font=(p/'original-font.ttf').read_bytes();assert h(font)=='3b84fed754260e6ff2febebca17848ca39adc2840675cef8525e3a7f7b0ee3eb'
ID='ISO-VERTICAL-TJ-ADVANCE-01';W,H=576,176
ops=['1 g 0 0 576 176 re f 0 g'];regions=[]
for i,(name,kind) in enumerate([('signed-vertical','signed'),('positioned-control','horizontal'),('flat-control','flat'),('zero-TJ-control','zero')]):
 ops.append(f'q 1 0 0 1 {144*i} 0 cm')
 if kind in ['signed','zero']:ops.append('BT /FV 40 Tf 100 Tz 1 0 0 1 72 144 Tm '+('[<0001> 250 <0001> -500 <0001>] TJ ET' if kind=='signed' else '[<0001> 0 <0001> 0 <0001>] TJ ET'))
 elif kind=='horizontal':ops.append('BT /FH 40 Tf 100 Tz '+' '.join(f'1 0 0 1 60 {y} Tm <0001> Tj' for y in [112,62,42])+' ET')
 else:ops.append(' '.join(f'60 {y} 8 12 re f' for y in [112,62,42]))
 ops.append('Q');zero=kind=='zero';probes=[('first',[62,114,4,8],0),('positive-TJ-origin',[62,64,4,6],255 if zero else 0),('negative-TJ-origin',[62,44,4,6],255 if zero else 0),('zero-second-origin',[62,78,4,4],0 if zero else 255),('zero-third-origin',[62,34,4,4],0 if zero else 255),('wrong-positive-sign',[62,86,4,4],255),('wrong-negative-sign',[62,24,4,4],255),('left-shape-guard',[52,114,4,8],255),('right-shape-guard',[72,114,4,8],255),('left-page-guard',[12,24,8,120],255),('right-page-guard',[110,24,8,120],255),('above',[40,160,56,8],255),('below',[40,8,56,8],255)]
 for n,r,v in probes:regions.append(dict(id=name+'/'+n,rect=[144*i+r[0],*r[1:]],rgb=[v]*3))
content=('\n'.join(ops)+'\n').encode()
def stream(attrs,data):return f'<< {attrs} /Length {len(data)} >>\nstream\n'.encode()+data+b'\nendstream'
objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 576 176] /CropBox [0 0 576 176] /Resources << /Font << /FV 5 0 R /FH 6 0 R >> >> /Contents 4 0 R >>',stream('',content),b'<< /Type /Font /Subtype /Type0 /BaseFont /OriginalVerticalCID /Encoding /Identity-V /DescendantFonts [7 0 R] >>',b'<< /Type /Font /Subtype /Type0 /BaseFont /OriginalVerticalCID /Encoding /Identity-H /DescendantFonts [7 0 R] >>',b'<< /Type /Font /Subtype /CIDFontType2 /BaseFont /OriginalVerticalCID /CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> /FontDescriptor 8 0 R /CIDToGIDMap /Identity /DW 600 /W [1 [600 800]] /DW2 [800 -1000] >>',b'<< /Type /FontDescriptor /FontName /OriginalVerticalCID /Flags 4 /FontBBox [0 0 300 300] /ItalicAngle 0 /Ascent 800 /Descent -200 /CapHeight 700 /StemV 80 /FontFile2 9 0 R >>',stream(f'/Length1 {len(font)}',font)]
pdf=bytearray(b'%PDF-1.7\n% Original MIT signed vertical TJ at normal horizontal scaling\n');offs=[]
for i,o in enumerate(objs,1):offs.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+o+b'\nendobj\n'
x=len(pdf);pdf+=b'xref\n0 10\n0000000000 65535 f \n'
for off in offs:pdf+=f'{off:010d} 00000 n \n'.encode()
pdf+=f'trailer\n<< /Size 10 /Root 1 0 R >>\nstartxref\n{x}\n%%EOF\n'.encode();(p/'original.pdf').write_bytes(pdf)
models=[]
for name,ys in [('literal-correct',[112,62,42]),('ignore-TJ',[112,72,32]),('reverse-TJ-sign',[112,82,22]),('ignore-positive-TJ',[112,72,52]),('ignore-negative-TJ',[112,62,22])]:
 counts=[]
 for s in [1,2]:
  bad=0
  for r in regions:
   if not r['id'].startswith('signed-vertical/'):continue
   x,y,w,hh=r['rect']
   for yy in range(y*s,(y+hh)*s):
    for xx in range(x*s,(x+w)*s):
     px,py=(xx+.5)/s,(yy+.5)/s;black=60<=px<68 and any(v<=py<v+12 for v in ys);bad+=([0,0,0] if black else [255,255,255])!=r['rgb']
  counts.append(bad)
 if name=='literal-correct':assert counts==[0,0]
 else:assert min(counts)>0;models.append(dict(model=name,scope='signed vertical target only; controls unchanged',wrong_pixel_visits_72_144=counts))
visits=sum(r['rect'][2]*r['rect'][3] for r in regions);o=dict(id=ID,width=W,height=H,coordinate_system='PDF bottom-left x,y,width,height; exact interiors away from glyph edges',formula='At Tz100: glyph advance -40; TJ250 adds -10; TJ-500 adds +20 to the vertical text-matrix origin.',vertical_origins_y=[144,94,74],paint_origins_y=[112,62,42],zero_TJ_paint_origins_y=[112,72,32],horizontal_scale=100,regions=regions,tolerance=0,visits_72=visits,models=models,contract='Signed vertical TJ displacement at normal horizontal scaling only; no nondefault-Tz, W2/default-metric, horizontal TJ or historical-held pass credit.')
(p/'oracle.json').write_text(json.dumps(o,indent=2)+'\n');ob=(p/'oracle.json').read_bytes();(p/'manifest.json').write_text(json.dumps(dict(cases=[dict(id=ID,file='original.pdf',sha256=h(pdf),dpis=[72,144],license='MIT',annotations='none',user_unit=1)]),indent=2)+'\n')
t=(p/'author-template.cs.txt').read_text().replace('VerticalCidMetricsTests','VerticalTjAdvanceTests').replace('VerticalMetricsMatchExplicitOriginsAndFlatPaths','SignedVerticalTjMatchesExplicitPositions').replace('432 * scale','576 * scale').replace('160 * scale','176 * scale').replace('6024',str(visits)).replace('vertical-cid-metrics','vertical-tj-advance').replace('Trait("Section", "9.7.4.3")','Trait("Section", "9.4.3")');t=t.replace('// ISO 32000-1:2008 9.7.4.3: CID vertical origin vectors and displacement follow DW2/W2.','// ISO 32000-1:2008 9.4.3/9.4.4: signed vertical TJ at normal horizontal scaling.')
for var,data in [('Pdf',pdf),('Oracle',ob)]:
 t=re.sub(r'private const string '+var+r' = "[^"]*";',f'private const string {var} = "{base64.b64encode(data).decode()}";',t);t=re.sub(r'Decode\('+var+r', "[^"]*"\)',f'Decode({var}, "{h(data)}")',t)
(p/'VerticalTjAdvanceTests.cs').write_text(t);print(json.dumps(dict(id=ID,pdf_bytes=len(pdf),pdf_sha256=h(pdf),oracle_sha256=h(ob),source_sha256=h(t.encode()),regions=len(regions),visits_72_144=[visits,4*visits],models=models),indent=2))
