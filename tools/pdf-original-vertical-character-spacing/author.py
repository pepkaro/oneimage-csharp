# SPDX-License-Identifier: MIT
# Original signed vertical character-spacing fixture with independent literal positions.
from pathlib import Path
import json,hashlib,base64,re
p=Path(__file__).resolve().parent;h=lambda b:hashlib.sha256(b).hexdigest();ID='ISO-VERTICAL-TC-01';W,H=1008,176
font=(p/'original-font.ttf').read_bytes();assert h(font)=='3b84fed754260e6ff2febebca17848ca39adc2840675cef8525e3a7f7b0ee3eb'
positive=[112,78,44];negative=[112,66,20];zero=[112,72,32]
cells=[('positive','vertical',6,positive),('negative','vertical',-6,negative),('positive-positioned','horizontal',0,positive),('negative-positioned','horizontal',0,negative),('positive-flat','flat',0,positive),('negative-flat','flat',0,negative),('zero-control','vertical',0,zero)]
ops=['1 g 0 0 1008 176 re f 0 g'];regions=[]
for i,(name,kind,tc,ys) in enumerate(cells):
 dx=144*i;ops.append(f'q 1 0 0 1 {dx} 0 cm')
 if kind=='vertical':ops.append(f'BT /FV 40 Tf 100 Tz 0 Tw {tc} Tc 1 0 0 1 72 144 Tm <000100010001> Tj ET')
 elif kind=='horizontal':ops.append('BT /FH 40 Tf 100 Tz 0 Tw 0 Tc '+' '.join(f'1 0 0 1 60 {y} Tm <0001> Tj' for y in ys)+' ET')
 else:
  for y in ys:ops.append(f'60 {y} 8 12 re f')
 ops.append('Q')
 for g,y in enumerate(ys):
  for label,rgb,rect in [('core',0,[62,y+4,4,4]),('above',255,[62,y+14,4,2]),('below',255,[62,y-4,4,2]),('left',255,[54,y+2,4,8]),('right',255,[70,y+2,4,8])]:
   regions.append(dict(id=f'{name}/glyph-{g}/{label}',rect=[dx+rect[0],*rect[1:]],rgb=[rgb]*3))
 for label,rect in [('left-paper',[24,16,8,132]),('right-paper',[96,16,8,132]),('above-paper',[56,144,24,8]),('below-paper',[56,4,24,8])]:regions.append(dict(id=name+'/'+label,rect=[dx+rect[0],*rect[1:]],rgb=[255]*3))
ops.append('0 g 992 160 6 6 re f')
for n,r,c in [('above',[8,160,976,8],255),('below',[8,4,976,8],255),('left-page',[2,16,4,140],255),('right-page',[1002,16,4,140],255),('orientation',[993,161,4,4],0)]:regions.append(dict(id=n,rect=r,rgb=[c]*3))
content=('\n'.join(ops)+'\n').encode()
def stream(attrs,data):return f'<< {attrs} /Length {len(data)} >>\nstream\n'.encode()+data+b'\nendstream'
objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 1008 176] /CropBox [0 0 1008 176] /Resources << /Font << /FV 5 0 R /FH 6 0 R >> >> /Contents 4 0 R >>',stream('',content),b'<< /Type /Font /Subtype /Type0 /BaseFont /OriginalVerticalCID /Encoding /Identity-V /DescendantFonts [7 0 R] >>',b'<< /Type /Font /Subtype /Type0 /BaseFont /OriginalVerticalCID /Encoding /Identity-H /DescendantFonts [7 0 R] >>',b'<< /Type /Font /Subtype /CIDFontType2 /BaseFont /OriginalVerticalCID /CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> /FontDescriptor 8 0 R /CIDToGIDMap /Identity /DW 600 /W [1 [600 800]] /DW2 [800 -1000] >>',b'<< /Type /FontDescriptor /FontName /OriginalVerticalCID /Flags 4 /FontBBox [0 0 300 300] /ItalicAngle 0 /Ascent 800 /Descent -200 /CapHeight 700 /StemV 80 /FontFile2 9 0 R >>',stream(f'/Length1 {len(font)}',font)]
pdf=bytearray(b'%PDF-1.7\n% Original MIT signed vertical Tc at normal horizontal scaling\n');offs=[]
for i,o in enumerate(objs,1):offs.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+o+b'\nendobj\n'
x=len(pdf);pdf+=b'xref\n0 10\n0000000000 65535 f \n'
for off in offs:pdf+=f'{off:010d} 00000 n \n'.encode()
pdf+=f'trailer\n<< /Size 10 /Root 1 0 R >>\nstartxref\n{x}\n%%EOF\n'.encode();(p/'original.pdf').write_bytes(pdf)
def boxes(ys,xs=(60,60,60)):return [(x,y,8,12) for x,y in zip(xs,ys)]
models={'literal-correct':[boxes(positive),boxes(negative)],'ignore-Tc':[boxes(zero),boxes(zero)],'reverse-Tc-sign':[boxes(negative),boxes(positive)],'apply-Tc-horizontally':[boxes(zero,[60,66,72]),boxes(zero,[60,54,48])],'multiply-Tc-by-font-size':[boxes([112,312,512]),boxes([112,-168,-448])]};checks=[]
for name,panels in models.items():
 counts=[]
 for s in [1,2]:
  bad=0
  for r in regions:
   panel=0 if r['id'].startswith('positive/') else 1 if r['id'].startswith('negative/') else None
   if panel is None:continue
   x,y,w,hh=r['rect']
   for yy in range(y*s,(y+hh)*s):
    for xx in range(x*s,(x+w)*s):
     px=(xx+.5)/s-144*panel;py=(yy+.5)/s
     black=any(a<=px<a+c and b<=py<b+d for a,b,c,d in panels[panel]);actual=0 if black else 255;bad+=actual!=r['rgb'][0]
  counts.append(bad)
 if name=='literal-correct':assert counts==[0,0],counts
 else:assert min(counts)>0;checks.append(dict(model=name,scope='Two signed vertical subject panels only; independent controls unchanged',paint_rectangles_by_panel=panels,wrong_pixel_visits_72_144=counts))
visits=sum(r['rect'][2]*r['rect'][3] for r in regions);o=dict(id=ID,width=W,height=H,coordinate_system='PDF bottom-left x,y,width,height; exact opaque black/white interiors at least two points away from glyph outlines',contract='At Tz100, signed Tc is added to each vertical displacement in unscaled text-space units: positive reduces downward spacing and negative expands it. No numeric TJ, Tw eligibility or nondefault scaling assertion.',math=dict(font_size=40,vertical_advance=-1000,units_per_em=1000,positive_Tc=6,negative_Tc=-6,advances_y=[-34,-46,-40],text_origins_y=[[144,110,76],[144,98,52],[144,104,64]],paint_origins_y=[positive,negative,zero],paint_x=60,paint_size=[8,12],position_vector_shift=[-12,-32],horizontal_scale=100,word_spacing=0),cells=[dict(name=n,kind=k,Tc=tc,paint_ys=ys,translation_x=i*144) for i,(n,k,tc,ys) in enumerate(cells)],regions=regions,tolerance=0,visits_72=visits,models=checks)
(p/'oracle.json').write_text(json.dumps(o,indent=2)+'\n');ob=(p/'oracle.json').read_bytes();(p/'manifest.json').write_text(json.dumps(dict(cases=[dict(id=ID,file='original.pdf',sha256=h(pdf),dpis=[72,144],license='MIT',annotations='none',user_unit=1)]),indent=2)+'\n')
t=(p/'author-template.cs.txt').read_text().replace('Ascii85PartialImageTests','VerticalCharacterSpacingTests').replace('Ascii85PartialGroupPreservesImageSamples','SignedVerticalCharacterSpacingMatchesLiteralPositions').replace('816 * scale','1008 * scale').replace('144 * scale','176 * scale').replace('19152',str(visits)).replace('ascii85-partial-image','vertical-character-spacing').replace('Trait("Section", "7.4.3")','Trait("Section", "9.3.2")');t=t.replace('// ISO 32000-1:2008 7.4.3/8.9: valid ASCII85 final-group output reaches the image in sample order.','// ISO 32000-1:2008 9.3.2/9.4.4: signed vertical Tc at normal horizontal scale.')
for var,data in [('Pdf',pdf),('Oracle',ob)]:
 t=re.sub(r'private const string '+var+r' = "[^"]*";',f'private const string {var} = "{base64.b64encode(data).decode()}";',t);t=re.sub(r'Decode\('+var+r', "[^"]*"\)',f'Decode({var}, "{h(data)}")',t)
(p/'VerticalCharacterSpacingTests.cs').write_text(t);print(json.dumps(dict(id=ID,pdf_bytes=len(pdf),pdf_sha256=h(pdf),font_sha256=h(font),oracle_sha256=h(ob),source_sha256=h(t.encode()),regions=len(regions),visits_72_144=[visits,4*visits],wrong_models=[dict(model=m['model'],wrong_pixel_visits_72_144=m['wrong_pixel_visits_72_144']) for m in checks]),indent=2))
