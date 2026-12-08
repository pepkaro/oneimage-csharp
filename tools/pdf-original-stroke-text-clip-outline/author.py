# SPDX-License-Identifier: MIT
"""Original Tr5 stroke-and-clip witness; exact owned font reused from earlier independent trial."""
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
black=[0,0,0];white=[255,255,255];content=[];regions=[];allmodel=[]
def frame(dx,h=4):return [dict(rect=r,rgb=black) for r in [[dx+48-h,32-h,24+2*h,h],[dx+48-h,64,24+2*h,h],[dx+48-h,32,h,32],[dx+72,32,h,32]]]
labels=['subject','explicit-path-clip-control','flat-frame-control','expanded-clip-negative']
for panel,label in enumerate(labels):
 dx=panel*160
 if label=='flat-frame-control':
  for r in frame(dx):content.append('0 g '+' '.join(map(str,r['rect']))+' re f')
 else:
  mode=5 if label=='subject' else 1
  content.append(f'q 8 w 0 G 0 g 0 j 10 M BT /F 40 Tf {mode} Tr 0 Tc 0 Tw 100 Tz 0 Ts 1 0 0 1 {dx+48} 32 Tm (A) Tj ET')
  if label=='explicit-path-clip-control':content.append(f'{dx+48} 32 24 32 re W n')
  elif label=='expanded-clip-negative':content.append(f'{dx+44} 28 32 40 re W n')
  content.append(f'1 g {dx+4} 4 136 96 re f Q')
 if label!='expanded-clip-negative':allmodel.extend(frame(dx))
 for name,r in [('outer-left',[dx+45,40,2,16]),('outer-right',[dx+73,40,2,16]),('outer-top',[dx+52,65,16,2]),('outer-bottom',[dx+52,29,16,2]),('bottom-left-corner',[dx+45,29,2,2]),('top-right-corner',[dx+73,65,2,2])]:regions.append(dict(id=label+'/'+name,rect=r,rgb=white if label=='expanded-clip-negative' else black))
 for name,r in [('inner-left-erased',[dx+49,40,2,16]),('inner-top-erased',[dx+52,61,16,2]),('glyph-interior',[dx+56,44,8,8]),('left-exterior',[dx+38,40,4,16]),('right-exterior',[dx+78,40,4,16]),('above-exterior',[dx+52,70,16,4]),('below-exterior',[dx+52,22,16,4]),('paper',[dx+8,16,8,64])]:regions.append(dict(id=label+'/'+name,rect=r,rgb=white))
content.append('0 g 624 96 8 8 re f');allmodel.append(dict(rect=[624,96,8,8],rgb=black));regions.append(dict(id='page/orientation',rect=[626,98,4,4],rgb=black))
proof=dict(standard='ISO 32000-1:2008 9.3.6 Table106 mode5 and final clipping paragraph; 8.5.3/8.5.4',font_sha256=H(font),font_provenance='Exact owned MIT font from earlier independent trial in this batch; its space-only reference hold remains separate and ungraded. No new font-design credit.',glyph='Ordinary embedded TrueType A is a closed600x800 rectangle at size40, producing[48,32,24,32]',line_width=8,outer_stroke_bbox=[44,28,32,40],text_clip='Unstroked glyph interior[48,32,24,32], committed atET after stroke painting',following_paint='Opaque white rectangle covers the full subject neighborhood; new glyph clip erases only the inner half of the stroke.',literal_black_after_repaint=frame(0),controls=['Tr1 stroke plus explicit glyph-interior path clip','Independent four filled outer-frame rectangles','Valid expanded-bbox path clip negative erases all stroke'],minimum_probe_boundary_distance_points=1,scope='Only mode5 outline-versus-stroke clipping/paint-order interaction; no generic stroke width, glyph clipping, font-design, q/Q, earlier no-outline exception or upstream credit',upstream_equivalence=False)
dump(c['proof'],proof)
widths=' '.join(map(str,[300]+[600]*33))
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {c["width"]} {c["height"]}] /Resources << /Font << /F 5 0 R >> >> /Contents 4 0 R >>',stream('\n'.join(content)+'\n'),f'<< /Type /Font /Subtype /TrueType /BaseFont /OriginalNoOutlineClip /FirstChar 32 /LastChar 65 /Widths [{widths}] /Encoding /WinAnsiEncoding /FontDescriptor 6 0 R >>','<< /Type /FontDescriptor /FontName /OriginalNoOutlineClip /Flags 32 /FontBBox [0 0 600 800] /ItalicAngle 0 /Ascent 800 /Descent -200 /CapHeight 800 /StemV 80 /MissingWidth 600 /FontFile2 7 0 R >>',stream(font,f'/Length1 {len(font)}')]
models={'literal-correct':frame(0),'erase-the-exterior-stroke-through-expanded-clip':[],'double-user-space-stroke-width':frame(0,8),'omit-following-white-paint':[dict(rect=[44,28,32,40],rgb=black),dict(rect=[52,36,16,24],rgb=white)]}
finish(dict(title=c['title'],id=c['slug'],**{'class':c['cls']},method=c['method'],comment='9.3.6 Tr5: stroke paints before glyph-interior clip; later white paint preserves only outer stroke.',section=c['section'],all_probe_model=allmodel),objects,dict(width=c['width'],height=c['height'],regions=regions),models)
