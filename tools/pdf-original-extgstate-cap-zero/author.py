# SPDX-License-Identifier: MIT
"""Original LC-zero versus omitted-LC render integration and flat controls."""
from author_support import *
C=json.loads((P/'config.json').read_text());black=[0]*3;white=[255]*3;ys=[100,64,28]
ops=['0 G 0 g 0 J 2 w /Square gs /Width gs 32 100 m 96 100 l S /Butt gs 32 64 m 96 64 l S /Square gs 32 28 m 96 28 l S'];regions=[];all_model=[]
for y,cap in zip(ys,[2,0,2]):ops.append(f'12 w {cap} J 160 {y} m 224 {y} l S')
for y,cap in zip(ys,[2,0,2]):ops.append(f'{282 if cap==2 else 288} {y-6} {76 if cap==2 else 64} 12 re f')
for y in ys:ops.append(f'12 w 2 J 416 {y} m 480 {y} l S')
for name,dx,caps in [('subject',0,[2,0,2]),('direct-J-control',128,[2,0,2]),('flat-control',256,[2,0,2]),('always-square-negative',384,[2,2,2])]:
 for i,(y,cap) in enumerate(zip(ys,caps)):
  all_model.append(dict(rect=[dx+(26 if cap==2 else 32),y-6,76 if cap==2 else 64,12],rgb=black))
  probes=[('body',[40,y-4,48,8],black),('left-extension',[28,y-2,2,4],black if cap==2 else white),('right-extension',[98,y-2,2,4],black if cap==2 else white),('left-exterior',[18,y-4,4,8],white),('right-exterior',[106,y-4,4,8],white),('above',[24,y+9,80,3],white),('below',[24,y-12,80,3],white)]
  for n,(x,yy,w,h),rgb in probes:regions.append(dict(id=f'{name}/row{i}/'+n,rect=[dx+x,yy,w,h],rgb=rgb))
ops.append('0 g 496 116 8 8 re f');all_model.append(dict(rect=[496,116,8,8],rgb=black));regions.append(dict(id='page/orientation',rect=[498,118,4,4],rgb=black));regions.append(dict(id='page/paper',rect=[4,16,8,96],rgb=white))
def model(caps):return [dict(rect=[26 if cap==2 else 32,y-6,76 if cap==2 else 64,12],rgb=black) for y,cap in zip(ys,caps)]
res='/ExtGState << /Square << /Type /ExtGState /LC 2 >> /Butt << /Type /ExtGState /LC 0 >> /Width << /Type /ExtGState /LW 12 >> >>'
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {C["width"]} {C["height"]}] /Resources << {res} >> /Contents 4 0 R >>',stream('\n'.join(ops)+'\n')]
finish(dict(title=C['title'],id=C['slug'],**{'class':C['cls']},method=C['method'],section=C['section'],comment='8.4.5 Table58 LC: explicit zero overrides square cap, omission preserves it.',all_probe_model=all_model),objects,dict(width=C['width'],height=C['height'],regions=regions),{'literal-correct':model([2,0,2]),'ignore-all-LC':model([0,0,0]),'ignore-explicit-LC-zero':model([2,2,2]),'omitted-LC-resets-on-Width-gs':model([0,0,2])})
dump(C['proof'],dict(license='MIT',clause='8.4.5 Table58 LC and cumulative gs;8.4.3.3 Table54',initial=dict(J=0,width=2),dictionaries=dict(Square=dict(LC=2),Butt=dict(LC=0),Width=dict(LW=12)),operations=['Square gs','Width gs omits LC','stroke row0','Butt gs explicitly resets LC to zero','stroke row1','Square gs reapplies LC2','stroke row2'],line_width=12,centerline_x=[32,96],row_y=ys,expected_caps=[2,0,2],flat_rectangles=[s['rect'] for s in model([2,0,2])],literal_geometry='Butt cap stops at32/96. Projecting square extends6 points to26/102. All body/cap probes are at least2 points from stroke and endpoint boundaries.',controls=['direct J sequence2,0,2 with matched width','independent filled rectangles','valid direct always-square negative'],minimum_probe_margin_points=2,scope='One serialized LC-zero versus omission integration assertion; no new basic cap geometry, generic gs accumulation, line-width, q/Q, parser-only or upstream-equivalence credit.'))
