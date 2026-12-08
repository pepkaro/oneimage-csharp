# SPDX-License-Identifier: MIT
# Original separate-text-object clip lifecycle; original MIT font reused exactly.
from pathlib import Path
from io import BytesIO
from datetime import datetime,timezone
import json,hashlib,struct,importlib.metadata
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from author_support import stream,finish,dump
P=Path(__file__).resolve().parent;c=json.loads((P/'config.json').read_text());H=lambda b:hashlib.sha256(b).hexdigest();assert importlib.metadata.version('fonttools')=='4.61.1'
# Entirely original ordinary font: empty .notdef/space and one rectangular marker.
order=['.notdef','space','A'];glyf={}
for name in order:
 pen=TTGlyphPen(None)
 if name=='A':
  pen.moveTo((0,0));pen.lineTo((0,800));pen.lineTo((600,800));pen.lineTo((600,0));pen.closePath()
 glyf[name]=pen.glyph()
fb=FontBuilder(1000,isTTF=True);fb.setupGlyphOrder(order);fb.setupCharacterMap({32:'space',65:'A'});fb.setupGlyf(glyf);fb.setupHorizontalMetrics({'.notdef':(600,0),'space':(300,0),'A':(600,0)});fb.setupHorizontalHeader(ascent=800,descent=-200)
fb.setupNameTable({'familyName':'Original No Outline Clip','styleName':'Regular','uniqueFontIdentifier':'OriginalNoOutlineClip-MIT-2026-v1','fullName':'Original No Outline Clip Regular','psName':'OriginalNoOutlineClip','version':'Version 1.0','copyright':'Original PDF Corpus contributors 2026. MIT licensed.','licenseDescription':'MIT; all glyph geometry and metrics independently authored for this fixture.'})
fb.setupOS2(sTypoAscender=800,sTypoDescender=-200,sTypoLineGap=0,usWinAscent=800,usWinDescent=200,usWeightClass=400,usWidthClass=5,fsSelection=64);fb.setupPost()
stamp=int((datetime(2026,1,1,tzinfo=timezone.utc)-datetime(1904,1,1,tzinfo=timezone.utc)).total_seconds());fb.setupHead(created=stamp,modified=stamp);fb.font.recalcTimestamp=False
out=BytesIO();fb.save(out);font=out.getvalue();(P/'original-font.ttf').write_bytes(font)
# Independently read back ordinary font tables and full-file checksum.
f=TTFont(BytesIO(font),checkChecksums=2,recalcBBoxes=False,recalcTimestamp=False);assert f.getBestCmap()=={32:'space',65:'A'};assert f['glyf']['space'].numberOfContours==0 and f['glyf']['.notdef'].numberOfContours==0 and f['glyf']['A'].numberOfContours==1
coords,ends,flags=f['glyf']['A'].getCoordinates(f['glyf']);assert list(coords)==[(0,0),(0,800),(600,800),(600,0)] and list(ends)==[3]
assert f['hmtx'].metrics=={'.notdef':(600,0),'space':(300,0),'A':(600,0)};assert f['head'].unitsPerEm==1000 and f['head'].created==stamp and f['head'].modified==stamp
padded=font+b'\0'*((-len(font))%4);checksum=sum(struct.unpack('>'+str(len(padded)//4)+'I',padded))&0xffffffff;assert checksum==0xB1B0AFBA
fontproof=dict(license='MIT',authorship='All glyphs, metrics and names authored here; no copied/system/upstream font data, instructions or repair.',fonttools_version='4.61.1',bytes=len(font),sha256=H(font),glyph_order=order,cmap={'32':'space','65':'A'},space_contours=0,marker_contours=1,marker_points=list(map(list,coords)),metrics={k:list(v) for k,v in f['hmtx'].metrics.items()},units_per_em=1000,fixed_created_modified=stamp,whole_file_checksum_hex=hex(checksum),readback_verified=True)
dump('font-proof.json',fontproof)
assert H(font)=='f24cf6e412c758e3b3a3aba281c91b127d8fbcaf14b66601e7b4b1f9c8c32148'

black=[0,0,0];white=[255,255,255];content=["1 g 0 0 640 144 re f"];regions=[];model=[]
first=[16,24,48,64];second=[64,64,48,64]
labels=['subject','path-clip-control','flat-control','visible-glyph-control','union-negative-control']
for panel,label in enumerate(labels):
 dx=panel*128
 if label=='subject':
  content.append(f"q BT /F 80 Tf 0 Tc 0 Tw 100 Tz 0 Ts 3 Tr 1 0 0 1 {dx+16} 24 Tm (A) Tj 7 Tr 1 0 0 1 {dx+64} 64 Tm (A) Tj ET 0 g {dx} 0 128 144 re f Q")
 elif label=='path-clip-control':
  content.append(f"q {dx+64} 64 48 64 re W n 0 g {dx} 0 128 144 re f Q")
 elif label=='flat-control':
  content.append(f"0 g {dx+64} 64 48 64 re f")
 elif label=='visible-glyph-control':
  content.append(f"q 0 g BT /F 80 Tf 0 Tc 0 Tw 100 Tz 0 Ts 0 Tr 1 0 0 1 {dx+64} 64 Tm (A) Tj ET Q")
 else:
  content.append(f"0 g {dx+16} 24 48 64 re {dx+64} 64 48 64 re f")
 model.append(dict(rect=[dx+64,64,48,64],rgb=black))
 if label=='union-negative-control':model.append(dict(rect=[dx+16,24,48,64],rgb=black))
 for name,rect,v in [
  ('earlier-invisible-lower',[24,32,24,16],0 if label=='union-negative-control' else 255),
  ('earlier-invisible-upper',[24,64,24,16],0 if label=='union-negative-control' else 255),
  ('later-clipping-lower',[72,72,32,16],0),
  ('later-clipping-upper',[72,104,32,16],0),
  ('outside-upper-left',[24,96,24,24],255),
  ('outside-lower-right',[80,32,24,16],255),
  ('left-paper',[4,16,4,112],255),
  ('right-paper',[116,16,4,112],255),
  ('lower-paper',[16,8,96,4],255),
  ('upper-paper',[16,132,96,4],255)]:
  regions.append(dict(id=label+'/'+name,rect=[dx+rect[0],rect[1],rect[2],rect[3]],rgb=[v]*3))
widths=' '.join(map(str,[300]+[600]*33))
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>',
f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {c["width"]} {c["height"]}] /CropBox [0 0 {c["width"]} {c["height"]}] /Resources << /Font << /F 5 0 R >> >> /Contents 4 0 R >>',
stream('\n'.join(content)+'\n'),
f'<< /Type /Font /Subtype /TrueType /BaseFont /OriginalNoOutlineClip /FirstChar 32 /LastChar 65 /Widths [{widths}] /Encoding /WinAnsiEncoding /FontDescriptor 6 0 R >>',
'<< /Type /FontDescriptor /FontName /OriginalNoOutlineClip /Flags 32 /FontBBox [0 0 600 800] /ItalicAngle 0 /Ascent 800 /Descent -200 /CapHeight 800 /StemV 80 /MissingWidth 600 /FontFile2 7 0 R >>',stream(font,f'/Length1 {len(font)}')]
models={'literal-correct':[dict(rect=second,rgb=black)],'retroactive-clip-all-glyphs':[dict(rect=first,rgb=black),dict(rect=second,rgb=black)],'keep-earlier-glyph-frame':[dict(rect=first,rgb=black)],'ignore-late-clipping-mode':[dict(rect=[0,0,128,144],rgb=black)]}
finish(dict(title=c['title'],id=c['slug'],**{'class':c['cls']},method=c['method'],comment='9.3.6: glyph outlines begin accumulating when a clipping text mode is selected within BT/ET.',section=c['section'],all_probe_model=model),objects,dict(id=c['iso'],width=c['width'],height=c['height'],regions=regions,tolerance=0,scope='One transition from invisible nonclipping text to clipping mode within one text object; no extraction, new font, spacing, or same-mode glyph-union credit.'),models)
dump(c['proof'],dict(license='MIT',font_sha256=H(font),new_font_design_credit=0,invisible_glyph_rect=first,clipping_glyph_rect=second,font_size=80,text_modes=[3,7],operator_legality='One BT/ET. Only text state, text positioning and text showing inside it. Enter clipping mode once and never return to a nonclipping mode before ET; q/Q and paths outside BT/ET.',controls=labels[1:],minimum_probe_edge_margin_points=4,negative_models=list(models)[1:],frozen_before_capture=True))
