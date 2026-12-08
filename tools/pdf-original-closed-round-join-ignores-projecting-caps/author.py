# SPDX-License-Identifier: MIT
"""Original closed round seam versus open square-capped return and flat neighborhoods."""
from author_support import *
C=json.loads((P/'config.json').read_text());black=[0]*3;white=[255]*3;content=[];regions=[];rects=[];circles=[]
def shape(r):return dict(rect=r,rgb=black)
bodies=[[80,48,96,64],[144,80,64,96],[80,144,96,64],[48,80,64,96]]
centers=[[80,80],[176,80],[176,176],[80,176]]
squares=[[48,48,32,32],[176,48,32,32],[176,176,32,32],[48,176,32,32]]
patches=[[54,64,4,4],[62,62,8,8],[198,188,4,4],[186,186,8,8]]
for panel,label in enumerate(['subject','butt-control','open-square-control','flat']):
 dx=panel*256
 if label=='flat':
  for x,y,w,h in bodies+patches:content.append(f'0 g {x+dx} {y} {w} {h} re f');rects.append(shape([x+dx,y,w,h]))
 else:
  cap=0 if label=='butt-control' else 2;ending=f'{dx+80} 80 l' if label=='open-square-control' else 'h'
  content.append(f'0 G 64 w {cap} J 1 j 10 M [] 0 d {dx+80} 80 m {dx+176} 80 l {dx+176} 176 l {dx+80} 176 l {ending} S')
  rects.extend(shape([x+dx,y,w,h]) for x,y,w,h in bodies)
  circles.extend(dict(center=[x+dx,y],radius=32,rgb=black) for x,y in centers)
  if label=='open-square-control':rects.append(shape([dx+48,48,32,32]))
 probes=[('seam/cap-only-corner',[51,51,4,4],black if label=='open-square-control' else white),('seam/round-beyond-bevel',[55,65,2,2],black),('seam/inner-sector',[64,64,4,4],black),('bottom-body',[88,52,72,16],black),('left-body',[52,88,16,72],black),('hole',[120,120,16,16],white),('far-corner/outside-round',[201,201,4,4],white),('far-corner/round-beyond-bevel',[199,189,2,2],black),('top-body',[88,184,72,16],black),('right-body',[184,88,16,72],black),('left-paper',[32,88,8,72],white),('bottom-paper',[88,32,72,8],white),('top-paper',[88,224,72,8],white)]
 for n,(x,y,w,h),rgb in probes:regions.append(dict(id=label+'/'+n,rect=[dx+x,y,w,h],rgb=rgb))
content.append('0 g 1008 240 8 8 re f');rects.append(shape([1008,240,8,8]));regions.append(dict(id='page/orientation',rect=[1010,242,4,4],rgb=black))
base=[shape(r) for r in bodies];rounds=[dict(center=c,radius=32,rgb=black) for c in centers]
triangles=[[[48,80],[80,48],[80,80]],[[176,48],[208,80],[176,80]],[[208,176],[176,208],[176,176]],[[80,208],[48,176],[80,176]]]
models={'literal-correct':dict(rectangles=base,circles=rounds),'apply-projecting-caps-at-closed-seam':dict(rectangles=base+[shape(squares[0])],circles=rounds),'use-miter-join-instead-of-round':dict(rectangles=base+[shape(r) for r in squares]),'use-bevel-join-instead-of-round':dict(rectangles=base,polygons=[dict(points=t,rgb=black) for t in triangles])}
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 1024 256] /Resources << >> /Contents 4 0 R >>',stream('\n'.join(content))]
finish(dict(title=C['title'],id=C['slug'],**{'class':C['cls']},method=C['method'],comment='8.5.3.2/8.4.3.4: closed round seam has no projecting endpoint cap.',section=C['section'],all_probe_model=dict(rectangles=rects,circles=circles)),objects,dict(width=1024,height=256,regions=regions),models)
dump(C['proof'],dict(license='MIT',iso=C['iso'],path=[[80,80],[176,80],[176,176],[80,176]],width=64,radius=32,join='round',subject_cap='projecting square',closed_with='h',controls=['same closed contour with butt cap','same coordinates with explicit open return and projecting caps','independently filled flat body/corner neighborhoods'],geometry=dict(body_rectangles=bodies,round_join_disks=centers,disk_radius=32,open_cap_extra=squares[0],flat_corner_patches=patches),probes=dict(cap_only_corner='[51,51,4,4] has dx,dy25..29 from80,80. Its closest point distance sqrt(25^2+25^2)>32, outside the round sector, but lies strictly inside the projecting-cap square[48,48,32,32].',round_not_bevel='[55,65,2,2] has dx23..25,dy13..15, farthest distance sqrt(25^2+15^2)<32, while every point lies outside the bevel line x+y>=128. Its circle margin exceeds2.8pt.',far_corner='Matching radius/interior/cap-square probes at176,176 verify round joining away from the seam; an accidental miter mode differs there too.',flat='Only declared neighborhoods are reproduced by flat rectangles; no full rounded-silhouette or antialiased-edge equivalence is asserted.'),basis='8.5.3.2 applies line caps to open unconnected ends and line joins to connected segments. h connects last to first. Table55 round join uses a circular arc of diameter line width. A nondegenerate closed contour has no endpoints to cap.',scope='Only independence of a solid closed round seam from projecting endpoint caps. No dashed/degenerate/tiny path, general cap-size, generic round-join, full-image or earlier closed-path credit.'))
