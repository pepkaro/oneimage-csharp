# SPDX-License-Identifier: MIT
"""Original regular cubic terminal cap with independent endpoint controls."""
from author_support import *
import math
C=json.loads((P/'config.json').read_text());black=[0]*3;white=[255]*3;regions=[];content=[]
def add(n,r,c):regions.append(dict(id=n,rect=r,rgb=c))
def rect(r):return dict(rect=r,rgb=black)
u=16/math.sqrt(2);wrong_poly=[[128+u,128-u],[128+2*u,128],[128,128+2*u],[128-u,128+u]]
full_rects=[];full_polys=[]
for panel,label in enumerate(['subject','butt','chord-cap','flat']):
 x=panel*224
 if label=='flat':content.append(f'0 g {x+112} 96 32 48 re f');full_rects.append(rect([x+112,96,32,48]))
 else:
  content.append(f'0 g 0 G 32 w {2 if label=="subject" else 0} J 0 j [] 0 d {x+32} 32 m {x+128} 32 {x+128} 80 {x+128} 128 c S')
  full_rects.append(rect([x+112,96,32,48 if label=='subject' else 32]))
  if label=='chord-cap':
   pts=[[a+x,b] for a,b in wrong_poly];content.append(' '.join(f'{a:.6f} {b:.6f} '+('m' if i==0 else 'l') for i,(a,b) in enumerate(pts))+' h f');full_polys.append(dict(points=pts,rgb=black))
 for n,r,c in [('tangent-only-lobe',[x+116,132,2,2],black if label in ['subject','flat'] else white),('cap-center',[x+130,132,4,4],white if label=='butt' else black),('square-corner',[x+114,140,1,2],black if label in ['subject','flat'] else white),('body-core',[x+124,112,8,8],black),('left-paper',[x+100,132,8,8],white),('right-paper',[x+156,132,8,8],white),('top-paper',[x+112,160,48,8],white)]:add(label+'/'+n,r,c)
 if label!='chord-cap':add(label+'/past-half-width-projection',[x+124,148,8,4],white)
content.append('0 g 880 192 8 8 re f');full_rects.append(rect([880,192,8,8]));add('page/orientation',[882,194,4,4],black);add('page/bottom-left',[2,2,8,8],white);add('page/top-left',[2,196,8,8],white)
body=[rect([112,96,32,32])]
models={'literal-correct':[rect([112,96,32,48])],'use-endpoint-chord-for-cap-direction':dict(rectangles=body,polygons=[dict(points=wrong_poly,rgb=black)]),'use-butt-cap':body,'project-by-full-line-width':[rect([112,96,32,64])]}
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 896 208] /Resources << >> /Contents 4 0 R >>',stream('\n'.join(content))]
finish(dict(id=C['slug'],title='Cubic terminal projecting cap',**{'class':C['cls']},method=C['method'],comment='8.4.3.3/8.5.2.2: projecting cap follows the cubic terminal tangent.',section=C['section'],all_probe_model=dict(rectangles=full_rects,polygons=full_polys)),objects,dict(width=C['width'],height=C['height'],regions=regions),models)
dump(C['proof'],dict(license='MIT',iso=C['iso'],points=[[32,32],[128,32],[128,80],[128,128]],width=32,half_width=16,terminal_derivative=[0,144],endpoint_chord=[96,96],correct_terminal_cap=[112,128,32,16],wrong_chord_cap_polygon=wrong_poly,controls=['identical cubic with butt caps','butt cubic plus independent wrong-orientation cap polygon','flat local tangent rectangle'],analytic_curve=dict(x='128-96(1-t)^3',y='32+144t^2-48t^3',dx='288(1-t)^2',dy='144t(2-t)'),body_exclusion_proof='For t<=1/2, y<=62 and adding half-width16 stays below128. For t>=1/2, vertical deficit128-y>=132(1-t), while maximal upward normal offset <=(128/3)(1-t)^2<132(1-t). Thus the stroked curve body cannot reach any cap probe at y>=132. The start cap is below y48.',body_core_proof='For y112..120 the centerline x lies within127.834..128. The declared x124..132 core is within4.166 points of a curve point at equal y, safely inside radius16.',tangent_lobe_proof='At x116..118,y132..134 the correct cap is black. Relative to endpoint128,128, the endpoint-chord cap has axial coordinate(x+y-256)/sqrt(2)<0 throughout this box; the base is at0. Its body stays below128. The wrong-orientation control is white there.',projection_guard='The subject past-projection guard y148..152 lies beyond the proper cap ending144, but inside the full-width wrong model ending160.',scope='Declared endpoint neighborhoods only; no full cubic silhouette, approximation-flatness or existing miter-join/cap-distance coverage credit. All path-state operators precede path construction.'))
