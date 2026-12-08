# SPDX-License-Identifier: MIT
"""Owned fi design: affine font origin offset versus metric displacement."""
from author_support import *
C=json.loads((P/'config.json').read_text());black=[0,0,0];white=[255,255,255];regions=[];content=[];allmodel=[]
def shape(r):return dict(rect=r,rgb=black)
def glyph(x,y):return [shape([x,y,4,28]),shape([x,y+24,12,4]),shape([x,y+16,10,4]),shape([x+16,y,4,20]),shape([x+16,y+24,4,4])]
for panel,label in enumerate(['subject','translated-Tm-control','untranslated-control','flat']):
 dx=224*panel;origins=[(48,32),(80,32)] if label=='untranslated-control' else [(56,36),(88,36)]
 if label=='flat':
  for x,y in origins:
   for r in glyph(dx+x,y):content.append('0 g '+' '.join(map(str,r['rect']))+' re f')
 else:
  font='Offset' if label=='subject' else 'Plain';tx,ty=(56,36) if label=='translated-Tm-control' else (48,32)
  content.append(f'0 g BT /{font} 40 Tf 6 Tc 0 Tw 100 Tz 0 Ts 0 Tr 1 0 0 1 {dx+tx} {ty} Tm (AA) Tj ET')
 for i,(x,y) in enumerate(origins):
  allmodel.extend(glyph(dx+x,y))
  for n,r,c in [('f-stem',[dx+x+1,y+6,2,8],black),('f-top',[dx+x+5,y+25,6,2],black),('f-crossbar',[dx+x+5,y+17,4,2],black),('i-stem',[dx+x+17,y+6,2,10],black),('i-dot',[dx+x+17,y+25,2,2],black),('f-counter',[dx+x+6,y+6,4,8],white),('letter-gap',[dx+x+13,y+6,2,10],white),('i-dot-gap',[dx+x+17,y+21,2,2],white)]:regions.append(dict(id=label+f'/glyph-{i}/'+n,rect=r,rgb=c))
 for n,r,c in [('width-translation-site',[dx+97,42,2,8],black if label=='untranslated-control' else white),('width-drift-site',[dx+97,46,2,4],black if label=='untranslated-control' else white),('missing-offset-site',[dx+49,38,2,8],black if label=='untranslated-control' else white),('left-paper',[dx+16,24,8,48],white),('above',[dx+24,88,176,8],white),('below',[dx+24,16,176,8],white)]:regions.append(dict(id=label+'/'+n,rect=r,rgb=c))
content.append('0 g 880 112 8 8 re f');allmodel.append(shape([880,112,8,8]));regions.append(dict(id='page/orientation',rect=[882,114,4,4],rgb=black))
def font(name,matrix):return '<< /Type /Font /Subtype /Type3 /Name /'+name+' /FontBBox [0 0 500 700] /FontMatrix ['+matrix+'] /CharProcs << /fi 7 0 R /.notdef 8 0 R >> /Encoding << /Type /Encoding /Differences [65 /fi] >> /FirstChar 65 /LastChar 65 /Widths 9 0 R /Resources << >> >>'
outline='650 0 0 0 500 700 d1\n0 0 100 700 re f\n0 600 300 100 re f\n0 400 250 100 re f\n400 0 100 500 re f\n400 600 100 100 re f\n'
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 896 128] /CropBox [0 0 896 128] /Resources << /Font << /Offset 5 0 R /Plain 6 0 R >> >> /Contents 4 0 R >>',stream('\n'.join(content)),font('OriginalFiOffset','.001 0 0 .001 .2 .1'),font('OriginalFiLinear','.001 0 0 .001 0 0'),stream(outline),stream('0 0 0 0 0 0 d1\n'),'[650]']
models={'literal-correct':glyph(56,36)+glyph(88,36),'ignore-fontmatrix-translation':glyph(48,32)+glyph(80,32),'add-fontmatrix-x-offset-to-width':glyph(56,36)+glyph(96,36),'add-both-fontmatrix-offsets-to-displacement':glyph(56,36)+glyph(96,40),'apply-artwork-offset-twice':glyph(64,40)+glyph(96,40)}
finish(dict(title=C['title'],id=C['slug'],**{'class':C['cls']},method=C['method'],comment='9.6.5/9.2.4: FontMatrix translation changes glyph ink origin, not metric displacement.',section=C['section'],all_probe_model=allmodel),objects,dict(width=C['width'],height=C['height'],regions=regions),models)
dump(C['proof'],dict(license='MIT',iso=C['iso'],owned_glyph='Original MIT five-rectangle fi design reused byte-for-byte from draft152 author; no external fonts and no new glyph-design credit.',font_matrix=[.001,0,0,.001,.2,.1],linear_control_matrix=[.001,0,0,.001,0,0],size=40,width=650,char_spacing=6,artwork_offset=[8,4],text_origins=[[48,32],[80,32]],visible_glyph_origins=[[56,36],[88,36]],metric_displacement=[32,0],math='F maps glyph point(x,y) to(.001x+.2,.001y+.1); fontsize40 gives(.04x+8,.04y+4). Width is a displacement:650*.001*40 +6 =32, independent of the matrix translation.',controls='Linear FontMatrix with Tm shifted by8,4; untranslated linear-matrix negative; independent flat glyph rectangles at56,36 and88,36.',legality='All six FontMatrix values are ordinary valid affine parameters. Accurate glyph/font BBoxes; consistent d1/Widths650 and shared indirect Widths array. Complete simple Type3 Encoding/Resources in non-Tagged PDF1.7. Only legal text operators inside BT/ET. No ToUnicode, font parser repair, external font or malformed construction.',novel_scope='Only the separation of FontMatrix origin translation from per-glyph displacement is new. Rotation/linear scale, owned glyph shape, ordinary Tc and Tm translation are related controls and receive no new credit. No extraction or internal caching/call-count claim.'))
