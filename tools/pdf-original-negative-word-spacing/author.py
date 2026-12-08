# SPDX-License-Identifier: MIT
"""Owned geometric Type3 glyph and literal negative-word-spacing origins."""
from author_support import *
C=json.loads((P/'config.json').read_text());black=[0,0,0];white=[255,255,255];regions=[];content=[];allmodel=[]
def shape(r):return dict(rect=r,rgb=black)
def glyph(x,y):return [shape([x,y,4,24]),shape([x,y,16,4])]
for panel,label in enumerate(['subject','zero-Tw-control','explicit-position-control','flat']):
 dx=panel*256;second=96 if label=='zero-Tw-control' else 88;origins=[64,second]
 if label=='flat':
  for x in origins:
   for r in glyph(dx+x,32):content.append('0 g '+' '.join(map(str,r['rect']))+' re f')
 else:
  tw=-8 if label=='subject' else 0
  content.append(f'0 g BT /F0 32 Tf 4 Tc {tw} Tw 100 Tz 0 Ts 0 Tr 1 0 0 1 {dx+64} 32 Tm')
  content.append(f'(A) Tj 1 0 0 1 {dx+88} 32 Tm (A) Tj ET' if label=='explicit-position-control' else '(A A) Tj ET')
 for i,x in enumerate(origins):
  allmodel.extend(glyph(dx+x,32))
  for n,r,c in [('vertical-ink',[dx+x+1,38,2,14],black),('horizontal-ink',[dx+x+6,33,8,2],black),('counter',[dx+x+6,42,8,8],white)]:regions.append(dict(id=label+f'/glyph-{i}/'+n,rect=r,rgb=c))
 for n,r,c in [('clamped-Tw-site',[dx+97,40,2,12],black if label=='zero-Tw-control' else white),('absolute-Tw-site',[dx+105,40,2,12],white),('Tw-on-every-glyph-site',[dx+81,40,2,12],white),('left-paper',[dx+16,24,8,40],white),('right-paper',[dx+224,24,8,40],white),('above',[dx+24,80,208,8],white),('below',[dx+24,16,208,8],white)]:regions.append(dict(id=label+'/'+n,rect=r,rgb=c))
content.append('0 g 1008 112 8 8 re f');allmodel.append(shape([1008,112,8,8]));regions.append(dict(id='page/orientation',rect=[1010,114,4,4],rgb=black))
widths=' '.join(map(str,[250]+[0]*32+[500]));font='<< /Type /Font /Subtype /Type3 /Name /OriginalAsymmetricL /FontBBox [0 0 500 750] /FontMatrix [0.001 0 0 0.001 0 0] /CharProcs << /OriginalL 6 0 R /space 7 0 R /.notdef 8 0 R >> /Encoding << /Type /Encoding /Differences [32 /space 65 /OriginalL] >> /FirstChar 32 /LastChar 65 /Widths ['+widths+'] /Resources << >> >>'
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 1024 128] /CropBox [0 0 1024 128] /Resources << /Font << /F0 5 0 R >> >> /Contents 4 0 R >>',stream('\n'.join(content)),font,stream('500 0 0 0 500 750 d1\n0 0 125 750 re f\n0 0 500 125 re f\n'),stream('250 0 0 0 0 0 d1\n'),stream('0 0 0 0 0 0 d1\n')]
models={'literal-correct':glyph(64,32)+glyph(88,32),'clamp-negative-Tw-to-zero':glyph(64,32)+glyph(96,32),'take-absolute-Tw':glyph(64,32)+glyph(104,32),'apply-Tw-after-every-glyph':glyph(64,32)+glyph(80,32),'discard-character-spacing-when-Tw-negative':glyph(64,32)+glyph(80,32)}
finish(dict(title=C['title'],id=C['slug'],**{'class':C['cls']},method=C['method'],comment='9.3.3/9.4.4: negative Tw reduces only space advance and preserves nonzero Tc.',section=C['section'],all_probe_model=allmodel),objects,dict(width=C['width'],height=C['height'],regions=regions),models)
dump(C['proof'],dict(license='MIT',iso=C['iso'],owned_glyph='Original MIT asymmetricL design reused from draft144; new dictionary/space metrics authored, no external fonts and no font-design credit.',font=dict(font_matrix=[.001,0,0,.001,0,0],size=32,letter_width=500,space_width=250,space_code=32,char_spacing=4,word_spacing=-8,horizontal_scale=100),subject=dict(first_origin=[64,32],letter_advance=20,space_advance=4,second_origin=[88,32],formula='64 + (500*0.001*32 +4) +(250*0.001*32 +4 -8) =88'),zero_Tw_control=dict(second_origin=[96,32],space_advance=12),controls=['Tw0 identical string with second origin96','Two explicitly positioned visible glyphs at64 and88 without a space','Independent flat L rectangles at64 and88'],wrong_models='Clamping negativeTw gives96; absoluteTw gives104; wrongly applyingTw to non-space glyphs or droppingTc gives80. Frozen probes discriminate every model.',legality='Ordinary horizontal simple Type3 font with complete explicit Encoding, Resources, metrics and CharProcs. Actual single-byte code32 maps to a valid blank space glyph with matching250-unit width. All text-state/position/show operators are legal inside BT/ET; no q/Q/cm in text objects.',scope='Only signed-negative word-spacing displacement while retaining nonzero character spacing is new. Basic Tw eligibility, positiveTw, glyph geometry and generic Tj/Tm behavior receive no new credit.'))
