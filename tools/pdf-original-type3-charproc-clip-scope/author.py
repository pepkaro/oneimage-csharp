# SPDX-License-Identifier: MIT
"""Original Type3 ring/square glyphs with independently scoped flat clipping controls."""
from author_support import *
C=json.loads((P/'config.json').read_text());black=[0,0,0];white=[255,255,255];regions=[];content=[];allmodel=[]
def shape(r):return dict(rect=r,rgb=black)
def ring(dx):return [shape([dx+32,32,30,10]),shape([dx+32,52,30,10]),shape([dx+32,42,10,10]),shape([dx+52,42,10,10])]
def complete(dx,full_marker=False):return ring(dx)+[shape([dx+72,32,30,30]),shape([dx+128,32,64 if full_marker else 48,24])]
for panel,label in enumerate(['subject','explicit-qQ-control','unrestored-clip-control','flat']):
 dx=224*panel
 if label=='flat':
  for r in complete(dx):content.append('0 g '+' '.join(map(str,r['rect']))+' re f')
 else:
  content.append(f'q {dx+16} 16 160 80 re W n 0 g')
  if label=='subject':content.append(f'BT /F0 40 Tf 0 Tc 0 Tw 100 Tz 0 Ts 0 Tr 1 0 0 1 {dx+32} 32 Tm (AB) Tj ET')
  else:
   if label=='explicit-qQ-control':content.append('q')
   content.append(f'{dx+32} 32 30 30 re {dx+42} 42 10 10 re W* n {dx+32} 32 30 30 re f')
   if label=='explicit-qQ-control':content.append('Q')
   content.append(f'{dx+72} 32 30 30 re f')
  content.append(f'{dx+128} 32 64 24 re f Q')
 allmodel.extend(ring(dx) if label=='unrestored-clip-control' else complete(dx))
 negative=label=='unrestored-clip-control'
 for n,r,c in [('ring-bottom',[36,34,20,4],black),('ring-top',[36,56,20,4],black),('ring-left',[34,44,4,6],black),('ring-right',[56,44,4,6],black),('ring-hole',[44,44,6,6],white),('next-glyph-core',[78,38,18,18],white if negative else black),('caller-marker-core',[134,38,28,12],white if negative else black),('caller-marker-last-core',[168,38,4,12],white if negative else black),('outside-inherited-clip',[180,38,8,12],white),('below-glyphs',[32,20,80,6],white),('above-glyphs',[32,70,80,8],white),('left-paper',[4,24,6,64],white),('right-paper',[202,24,6,64],white)]:regions.append(dict(id=label+'/'+n,rect=[dx+r[0],*r[1:]],rgb=c))
content.append('0 g 880 112 8 8 re f');allmodel.append(shape([880,112,8,8]));regions.append(dict(id='page/orientation',rect=[882,114,4,4],rgb=black))
font='<< /Type /Font /Subtype /Type3 /Name /OriginalClipGlyphs /FontBBox [0 0 750 750] /FontMatrix [.001 0 0 .001 0 0] /CharProcs << /ring 6 0 R /square 7 0 R /.notdef 9 0 R >> /Encoding << /Type /Encoding /Differences [65 /ring /square] >> /FirstChar 65 /LastChar 66 /Widths 8 0 R /Resources << >> >>'
ringproc='1000 0 0 0 750 750 d1\n0 0 750 750 re\n250 250 250 250 re\nW* n\n0 0 750 750 re f\n';squareproc='1000 0 0 0 750 750 d1\n0 0 750 750 re f\n'
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 896 128] /CropBox [0 0 896 128] /Resources << /Font << /F0 5 0 R >> >> /Contents 4 0 R >>',stream('\n'.join(content)),font,stream(ringproc),stream(squareproc),'[1000 1000]',stream('0 0 0 0 0 0 d1\n')]
models={'literal-correct':complete(0),'leak-glyph-local-clip':ring(0),'ignore-charproc-clip':[shape([32,32,30,30]),shape([72,32,30,30]),shape([128,32,48,24])],'restore-page-clip-instead-of-inherited-clip':complete(0,True)}
finish(dict(title=C['title'],id=C['slug'],**{'class':C['cls']},method=C['method'],comment='9.6.5/8.5.4: CharProc clip is local and the inherited caller clip is restored.',section=C['section'],all_probe_model=allmodel),objects,dict(width=C['width'],height=C['height'],regions=regions),models)
dump(C['proof'],dict(license='MIT',iso=C['iso'],font=dict(owned_design='New original rectangular ring and filled-square glyphs; no external font assets.',matrix=[.001,0,0,.001,0,0],size=40,widths=[1000,1000],d1_bbox=[0,0,750,750],font_bbox=[0,0,750,750],codes=[65,66],glyph_origins=[[32,32],[72,32]]),glyph_clip=dict(outer=[0,0,750,750],hole=[250,250,250,250],operator='W* n',visible_ring_outer=[32,32,30,30],visible_hole=[42,42,10,10]),caller_clip=[16,16,160,80],caller_marker=[128,32,64,24],expected_marker_intersection=[128,32,48,24],controls=['Explicit page q/Q-scoped equivalent ring clip under same caller clip','Valid intentionally retained clip negative, expected to suppress next square and marker','Independent flat ring/square/intersection geometry with no clipping operators'],legality='Non-Tagged PDF1.7; matching1000-unit Widths/d1 metrics, accurate BBoxes, complete Encoding/Resources and shared indirect Widths array. Every glyph begins d1; each path is completed before subsequent state/paint. No q/Q inside BT/ET. The ring hole requires the CharProc W*; FontBBox/d1 bbox alone cannot create it.',scope='Only glyph-defined clip isolation and restoration to inherited clipping state is new. Text rendering mode7 behavior, ordinary even-odd ring shape, Form bounds, generic q/Q and glyph metrics get no extra credit. No internal-cache or extraction claim.'))
