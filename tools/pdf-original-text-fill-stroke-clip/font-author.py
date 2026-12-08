# SPDX-License-Identifier: MIT
"""Deterministic owned MIT rectangle font, exact reuse from qualified draft159."""
from pathlib import Path
from io import BytesIO
from datetime import datetime,timezone
import json,hashlib,struct,importlib.metadata
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
def dump(name,obj):
 (P/name).write_text(json.dumps(obj,indent=2)+'\n')
P=Path(__file__).resolve().parent;H=lambda b:hashlib.sha256(b).hexdigest();assert importlib.metadata.version('fonttools')=='4.61.1'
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
