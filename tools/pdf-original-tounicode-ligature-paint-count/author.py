# SPDX-License-Identifier: MIT
"""Original fi outline: Unicode sequences describe content, not extra painted glyphs."""
from author_support import *
C=json.loads((P/'config.json').read_text());black=[0,0,0];white=[255,255,255];regions=[];content=[];allmodel=[]
def shape(r):return dict(rect=r,rgb=black)
def glyph(x,y):return [shape([x,y,4,28]),shape([x,y+24,12,4]),shape([x,y+16,10,4]),shape([x+16,y,4,20]),shape([x+16,y+24,4,4])]
for panel,label in enumerate(['subject','single-Unicode-control','no-ToUnicode-control','flat']):
 dx=panel*224
 if label=='flat':
  for x in [48,80]:
   for r in glyph(dx+x,32):content.append('0 g '+' '.join(map(str,r['rect']))+' re f')
 else:
  font={'subject':'Multi','single-Unicode-control':'Single','no-ToUnicode-control':'Plain'}[label]
  content.append(f'0 g BT /{font} 40 Tf 6 Tc 0 Tw 100 Tz 0 Ts 0 Tr 1 0 0 1 {dx+48} 32 Tm (AA) Tj ET')
 for i,x in enumerate([48,80]):
  allmodel.extend(glyph(dx+x,32))
  for n,r,c in [('f-stem',[dx+x+1,38,2,8],black),('f-top',[dx+x+5,57,6,2],black),('f-crossbar',[dx+x+5,49,4,2],black),('i-stem',[dx+x+17,38,2,10],black),('i-dot',[dx+x+17,57,2,2],black),('f-counter',[dx+x+6,38,4,8],white),('letter-gap',[dx+x+13,38,2,10],white),('i-dot-gap',[dx+x+17,53,2,2],white)]:regions.append(dict(id=label+f'/glyph-{i}/'+n,rect=r,rgb=c))
 for n,r in [('extra-third-glyph',[dx+113,38,2,10]),('extra-fourth-glyph',[dx+145,38,2,10]),('left-paper',[dx+16,24,8,48]),('above',[dx+24,88,176,8]),('below',[dx+24,16,176,8])]:regions.append(dict(id=label+'/'+n,rect=r,rgb=white))
content.append('0 g 880 112 8 8 re f');allmodel.append(shape([880,112,8,8]));regions.append(dict(id='page/orientation',rect=[882,114,4,4],rgb=black))
def font(extra):return '<< /Type /Font /Subtype /Type3 /Name /OriginalFi /FontBBox [0 0 500 700] /FontMatrix [0.001 0 0 0.001 0 0] /CharProcs << /fi 8 0 R /.notdef 9 0 R >> /Encoding << /Type /Encoding /Differences [65 /fi] >> /FirstChar 65 /LastChar 65 /Widths [650] /Resources << >> '+extra+' >>'
def cmap(name,dest):return '/CIDInit /ProcSet findresource begin\n12 dict begin\nbegincmap\n/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def\n/CMapName /'+name+' def\n/CMapType 2 def\n1 begincodespacerange\n<00> <FF>\nendcodespacerange\n1 beginbfchar\n<41> <'+dest+'>\nendbfchar\nendcmap\nCMapName currentdict /CMap defineresource pop\nend\nend\n'
outline='650 0 0 0 500 700 d1\n0 0 100 700 re f\n0 600 300 100 re f\n0 400 250 100 re f\n400 0 100 500 re f\n400 600 100 100 re f\n'
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 896 128] /CropBox [0 0 896 128] /Resources << /Font << /Multi 5 0 R /Single 6 0 R /Plain 7 0 R >> >> /Contents 4 0 R >>',stream('\n'.join(content)),font('/ToUnicode 10 0 R'),font('/ToUnicode 11 0 R'),font(''),stream(outline),stream('0 0 0 0 0 0 d1\n'),stream(cmap('OriginalFiSequence','00660069')),stream(cmap('OriginalFiPresentation','FB01'))]
models={'literal-correct':glyph(48,32)+glyph(80,32),'expand-two-Unicode-characters-to-two-painted-glyphs':sum([glyph(x,32) for x in [48,80,112,144]],[]),'multiply-advance-by-Unicode-sequence-length':glyph(48,32)+glyph(112,32),'replace-encoded-glyph-selection-with-unmapped-Unicode':[]}
finish(dict(title=C['title'],id=C['slug'],**{'class':C['cls']},method=C['method'],comment='9.10.3/9.6.5: multi-character ToUnicode text does not expand per-code glyph painting or width.',section=C['section'],all_probe_model=allmodel),objects,dict(width=C['width'],height=C['height'],regions=regions),models)
dump(C['proof'],dict(license='MIT',iso=C['iso'],font=dict(original_design='Five newly authored rectangles depict an ordinary fi ligature; no borrowed font assets.',bbox=[0,0,500,700],width=650,font_matrix=[.001,0,0,.001,0,0],size=40,char_spacing=6,code=65,glyph_name='fi'),ToUnicode=dict(subject='<41> maps to UTF16BE00660069 (f,i)',control='<41> maps to UTF16BEFB01 (fi presentation character)',third_control='Same font dictionary without optional ToUnicode',codespace=['00','FF']),literal_origins=[[48,32],[80,32]],advance_formula='650*0.001*40 +6 =32 per encoded glyph, regardless of Unicode character count',controls='Three identical Type3 encodings/metrics/CharProcs differ only in optional ToUnicode mapping; fourth panel independently paints flat geometry.',legality='Simple-font ToUnicode codespaces are one byte and map to UTF16BE sequences as required by9.10.3. The Type3 encoding chooses CharProc/fi from each single-byte code under9.6.5. All dictionaries have explicit valid resources, metrics and CharProcs; non-Tagged PDF1.7. No external font parser or font repair.',scope='Only visual encoded-glyph count and metric advance independence from a multicharacter ToUnicode value is new. Existing CMap sequence parsing is already covered and receives no credit. No extraction-string assertion or reading-order/ActualText equivalence claim.'))
