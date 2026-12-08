# SPDX-License-Identifier: MIT
"""Original legal text-object graphics-state persistence and flat controls."""
from author_support import *
C=json.loads((P/'config.json').read_text());red=[255,0,0];blue=[0,0,255];white=[255]*3;black=[0]*3;regions=[];content=[]
def add(n,r,c):regions.append(dict(id=n,rect=r,rgb=c))
def shape(r,c):return dict(rect=r,rgb=c)
def rect(r,c):return ' '.join(str(v//255) for v in c)+' rg '+' '.join(map(str,r))+' re f'
for panel,label in enumerate(['subject','explicit','flat']):
 x=panel*144
 for i,(y,visible) in enumerate([(24,True),(104,False)]):
  before=[x+24,y,16,16];glyph=[x+48,y,24,24];after=[x+84,y,16,16]
  if label=='flat':
   content += [rect(before,blue),rect(after,red),rect([x+24,y+34,80,12],red)]
   if visible:content.append(rect(glyph,red))
  else:
   content.append('0 0 1 rg 0 0 1 RG 4 w '+' '.join(map(str,before))+' re f')
   text=(f'/F 24 Tf 1 0 0 1 {x+48} {y} Tm (A) Tj' if visible else '')
   if label=='subject':content.append('BT 1 0 0 rg 1 0 0 RG 12 w '+text+' ET')
   else:content.append('1 0 0 rg 1 0 0 RG 12 w BT '+text+' ET 1 0 0 rg 1 0 0 RG 12 w')
   content.append(f'{x+84} {y} 16 16 re f {x+24} {y+40} m {x+104} {y+40} l S')
  for n,r,c in [('before',[x+28,y+4,8,8],blue),('glyph',[x+52,y+4,16,16],red if visible else white),('after-fill',[x+88,y+4,8,8],red),('stroke-center',[x+28,y+38,72,4],red),('stroke-bottom-wing',[x+28,y+35,72,2],red),('stroke-top-wing',[x+28,y+43,72,2],red),('below-stroke',[x+28,y+28,72,4],white),('above-stroke',[x+28,y+48,72,4],white),('first-gap',[x+42,y+4,4,8],white),('second-gap',[x+76,y+4,4,8],white),('outside-left',[x+8,y+36,8,8],white),('outside-right',[x+112,y+36,16,8],white)]:add(f'{label}/row{i}/{n}',r,c)
content.append(rect([416,176,8,8],black));add('page/orientation',[418,178,4,4],black);add('page/bottom-left',[2,2,8,8],white);add('page/top-left',[2,180,8,8],white)
def model(aftercolor,width):
 result=[]
 for y,visible in [(24,True),(104,False)]:
  result += [shape([24,y,16,16],blue),shape([84,y,16,16],aftercolor),shape([24,y+40-width/2,80,width],aftercolor)]
  if visible:result.append(shape([48,y,24,24],red))
 return result
models={'literal-correct':model(red,12),'restore-caller-color-and-width-at-ET':model(blue,4),'restore-only-color-at-ET':model(blue,12),'restore-only-width-at-ET':model(red,4)}
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 432 192] /Resources << /Font << /F 5 0 R >> >> /Contents 4 0 R >>',stream('\n'.join(content)),'<< /Type /Font /Subtype /Type3 /FontBBox [0 0 1000 1000] /FontMatrix [.001 0 0 .001 0 0] /CharProcs << /originalSquare 6 0 R >> /Encoding << /Type /Encoding /Differences [65 /originalSquare] >> /FirstChar 65 /LastChar 65 /Widths 7 0 R /Resources << >> >>',stream('1000 0 0 0 1000 1000 d1\n0 0 1000 1000 re f'),'[1000]']
finish(dict(id=C['slug'],title='Text object graphics state persistence',**{'class':C['cls']},method=C['method'],comment='9.4.1: legal color and line-width changes inside BT persist after ET.',section=C['section']),objects,dict(width=C['width'],height=C['height'],regions=regions),models)
dump(C['proof'],dict(license='MIT',iso=C['iso'],before=dict(fill=blue,stroke=blue,line_width=4),inside_text=dict(fill=red,stroke=red,line_width=12),after_ET=dict(fill=red,stroke=red,line_width=12),rows=['visible original d1 glyph','empty text object'],basis='Figure9 allows color and general graphics-state operators inside text objects. These parameters are not saved/restored at text-object boundaries; only text matrices have the BT/ET object lifetime. No q/Q/cm is used inside BT.',controls='Explicit outside-text color/width setting and independent flat rectangles; stroke wings distinguish12 from4 without antialias scoring.',font=dict(original_MIT=True,consistent_widths=True,accurate_bbox=True,resources='explicit empty dictionary, with no named glyph resources'),scope='General color/line-width persistence at ET only; no additional font rendering, text-matrix reset or q/Q coverage credit.'))
