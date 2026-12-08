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

black=[0,0,0];white=[255,255,255];content=["1 g 0 0 512 144 re f"];regions=[];model=[]
first=[16,24,48,64];second=[40,48,48,64];both=[40,48,24,40]
for panel,label in enumerate(["subject","path-intersection-control","flat-intersection-control","union-negative-control"]):
 dx=panel*128
 if label=="flat-intersection-control":
  content.append(f"0 g {dx+40} 48 24 40 re f")
 else:
  content.append("q")
  if label=="subject":
   for x,y in [(dx+16,24),(dx+40,48)]:
    content.append(f"BT /F 80 Tf 7 Tr 0 Tc 0 Tw 100 Tz 0 Ts 1 0 0 1 {x} {y} Tm (A) Tj ET")
  elif label=="path-intersection-control":
   content.append(f"{dx+16} 24 48 64 re W n {dx+40} 48 48 64 re W n")
  else:
   content.append(f"{dx+16} 24 48 64 re {dx+40} 48 48 64 re W n")
  content.append(f"0 g {dx} 0 128 144 re f Q")
 if label=="union-negative-control":model.extend([dict(rect=[dx+16,24,48,64],rgb=black),dict(rect=[dx+40,48,48,64],rgb=black)])
 else:model.append(dict(rect=[dx+40,48,24,40],rgb=black))
 for name,rect,v in [
  ("intersection",[44,52,16,32],0),
  ("first-only-lower",[20,28,16,12],0 if label=="union-negative-control" else 255),
  ("first-only-left",[20,64,12,16],0 if label=="union-negative-control" else 255),
  ("second-only-top",[72,92,12,12],0 if label=="union-negative-control" else 255),
  ("second-only-right",[72,56,12,16],0 if label=="union-negative-control" else 255),
  ("neither-bbox-hole",[72,28,12,12],255),
  ("outside-upper-left",[20,100,12,12],255),
  ("outside-bottom",[8,8,8,8],255),
  ("left-guard",[4,40,4,64],255),
  ("right-guard",[112,40,4,64],255)]:
  regions.append(dict(id=label+"/"+name,rect=[dx+rect[0],rect[1],rect[2],rect[3]],rgb=[v]*3))
content.append("0 g 496 128 8 8 re f");model.append(dict(rect=[496,128,8,8],rgb=black))
for name,rect,v in [("upper-paper",[8,120,472,4],255),("lower-paper",[8,2,472,4],255),("orientation",[498,130,4,4],0)]:
 regions.append(dict(id="page/"+name,rect=rect,rgb=[v]*3))
widths=" ".join(map(str,[300]+[600]*33))
objects=["<< /Type /Catalog /Pages 2 0 R >>","<< /Type /Pages /Count 1 /Kids [3 0 R] >>",
f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {c["width"]} {c["height"]}] /CropBox [0 0 {c["width"]} {c["height"]}] /Resources << /Font << /F 5 0 R >> >> /Contents 4 0 R >>',
stream("\n".join(content)+"\n"),
f"<< /Type /Font /Subtype /TrueType /BaseFont /OriginalNoOutlineClip /FirstChar 32 /LastChar 65 /Widths [{widths}] /Encoding /WinAnsiEncoding /FontDescriptor 6 0 R >>",
"<< /Type /FontDescriptor /FontName /OriginalNoOutlineClip /Flags 32 /FontBBox [0 0 600 800] /ItalicAngle 0 /Ascent 800 /Descent -200 /CapHeight 800 /StemV 80 /MissingWidth 600 /FontFile2 7 0 R >>",
stream(font,f"/Length1 {len(font)}")]
correct=[dict(rect=both,rgb=black)]
models={"literal-correct":correct,"union-across-ET":[dict(rect=first,rgb=black),dict(rect=second,rgb=black)],"keep-first-clip-only":[dict(rect=first,rgb=black)],"replace-with-second-clip":[dict(rect=second,rgb=black)]}
finish(dict(title=c["title"],id=c["slug"],**{"class":c["cls"]},method=c["method"],comment="9.3.6: separate ET glyph clips intersect, rather than union or replace the previous clip.",section=c["section"],all_probe_model=model),objects,dict(id=c["iso"],width=c["width"],height=c["height"],regions=regions,tolerance=0,scope="One successive text-object clipping integration assertion; no extraction or new font/advance/ordinary path intersection credit."),models)
dump(c["proof"],dict(license="MIT",font_sha256=H(font),new_font_design_credit=0,first_glyph_rect=first,second_glyph_rect=second,expected_intersection=both,text_mode=7,font_size=80,objects="two separately balanced BT/ET objects with explicit text state and Tm",following_paint="opaque black page rectangle after both ET commits",controls=["independent two path intersections","independent flat overlap rectangle","valid union path negative"],minimum_probe_edge_margin_points=4,negative_models=list(models)[1:],operator_legality="All q/Q and path operators at page level; all text showing inside separate BT/ET objects; no empty/space glyph",frozen_before_capture=True))
