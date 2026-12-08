# SPDX-License-Identifier: MIT
"""Original marked-ActualText scene; owned MIT fi design reused from draft152."""
from pathlib import Path
import json,hashlib
from author_support import stream,finish,dump
P=Path(__file__).resolve().parent;c=json.loads((P/'config.json').read_text());black=[0,0,0];white=[255,255,255]
def shape(r):return dict(rect=r,rgb=black)
def glyph(x,y):return [shape([x,y,4,28]),shape([x,y+24,12,4]),shape([x,y+16,10,4]),shape([x+16,y,4,20]),shape([x+16,y+24,4,4])]
regions=[];content=[];allmodel=[]
for panel,label in enumerate(['subject','span-no-replacement-control','unmarked-control','flat-control']):
 dx=panel*224
 if label=='flat-control':
  for x in [48,80,112]:
   for r in glyph(dx+x,32):content.append('0 g '+' '.join(map(str,r['rect']))+' re f')
 else:
  content.append('0 g')
  if label=='subject':content.append('/Span << /ActualText (fifi) >> BDC')
  elif label=='span-no-replacement-control':content.append('/Span << /Lang (en) >> BDC')
  # Complete text object is inside the marked sequence; no BDC/EMC inside BT/ET.
  content.append(f'BT /F 40 Tf 6 Tc 0 Tw 100 Tz 0 Ts 0 Tr 1 0 0 1 {dx+48} 32 Tm (A) Tj (A) Tj ET')
  if label!='unmarked-control':content.append('EMC')
  content.append(f'BT /F 40 Tf 6 Tc 0 Tw 100 Tz 0 Ts 0 Tr 1 0 0 1 {dx+112} 32 Tm (A) Tj ET')
 for i,x in enumerate([48,80,112]):
  allmodel.extend(glyph(dx+x,32))
  for n,r,rgb in [('f-stem',[dx+x+1,38,2,8],black),('f-top',[dx+x+5,57,6,2],black),('f-crossbar',[dx+x+5,49,4,2],black),('i-stem',[dx+x+17,38,2,10],black),('i-dot',[dx+x+17,57,2,2],black),('f-counter',[dx+x+6,38,4,8],white),('letter-gap',[dx+x+13,38,2,10],white),('i-dot-gap',[dx+x+17,53,2,2],white)]:regions.append(dict(id=label+f'/glyph{i}/'+n,rect=r,rgb=rgb))
 for n,r in [('no-extra-fourth',[dx+145,38,2,10]),('no-extra-fifth',[dx+177,38,2,10]),('left-paper',[dx+16,24,8,48]),('above',[dx+24,88,176,8]),('below',[dx+24,16,176,8])]:regions.append(dict(id=label+'/'+n,rect=r,rgb=white))
content.append('0 g 880 112 8 8 re f');allmodel.append(shape([880,112,8,8]));regions.append(dict(id='page/orientation',rect=[882,114,4,4],rgb=black))
outline='650 0 0 0 500 700 d1\n0 0 100 700 re f\n0 600 300 100 re f\n0 400 250 100 re f\n400 0 100 500 re f\n400 600 100 100 re f\n'
font='<< /Type /Font /Subtype /Type3 /Name /OriginalFi /FontBBox [0 0 500 700] /FontMatrix [0.001 0 0 0.001 0 0] /CharProcs << /fi 6 0 R /.notdef 7 0 R >> /Encoding << /Type /Encoding /Differences [65 /fi] >> /FirstChar 65 /LastChar 65 /Widths [650] /Resources << >> >>'
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {c["width"]} {c["height"]}] /Resources << /Font << /F 5 0 R >> >> /Contents 4 0 R >>',stream('\n'.join(content)+'\n'),font,stream(outline),stream('0 0 0 0 0 0 d1\n')]
models={'literal-correct':sum([glyph(x,32) for x in [48,80,112]],[]),'paint-replacement-characters-as-four-visible-glyphs':sum([glyph(x,32) for x in [48,80,112,144]],[]),'multiply-advance-by-replacement-length':glyph(48,32)+glyph(112,32),'suppress-marked-glyph-paint':glyph(112,32)}
proof=dict(clauses=['14.9.4 marked-content replacement text','14.6.1/14.6.2 marked sequences and property lists','9.4.3/9.4.4 encoded text showing and displacement','9.6.5 original Type3 glyph route'],replacement_text='fifi',visual_equivalence='Two original fi ligature glyphs depict the same fifi characters as the replacement; outside glyph is not in the span.',marked_sequence='Span BDC brackets one complete BT/ET containing two Tj operations; EMC precedes the following independent BT/ET. No marked-content operators inside graphics objects.',font=dict(reused_original_MIT_design='Draft152 fi outline; no new font-design credit',source_commit='5878ecaed58ee801ae241eb10f5676e44915b56e',source_author_sha256='cee263b991617335a004286744b7e9a11b034d80cd7c4d4cc38657a14f9a5381',charproc_sha256=hashlib.sha256(outline.encode()).hexdigest(),code=65,width=650,size=40,char_spacing=6,font_matrix=[.001,0,0,.001,0,0],ToUnicode='absent in every panel'),literal_origins=[[48,32],[80,32],[112,32]],marked_glyph_advance='650*.001*40+6=32 per encoded glyph',controls=['Same Span with Lang but no ActualText','Same unmarked text operations','Independent flat rectangle glyphs'],scope='Only visible BDC ActualText paint/position invariance is asserted. No extraction string, structure-element ActualText, reading order, narration, internal draw-call count or ToUnicode credit.',upstream_equivalence=False)
dump(c['proof'],proof)
finish(dict(title=c['title'],id=c['slug'],**{'class':c['cls']},method=c['method'],comment='14.9.4/14.6: Span ActualText describes replacement characters without replacing encoded glyph painting.',section=c['section'],all_probe_model=allmodel),objects,dict(width=c['width'],height=c['height'],regions=regions),models)
