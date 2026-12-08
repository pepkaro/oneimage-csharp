#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
from author_support import *
width,height=672,144
black=[0]*3;white=[255]*3
open_stroke=[[24,18,70,12],[82,18,12,76],[24,82,70,12]]
closed_stroke=[[122,18,76,12],[186,18,12,76],[122,82,76,12],[122,18,12,76]]
contours='24 24 m 88 24 l 88 88 l 24 88 l 128 24 m 192 24 l 192 88 l 128 88 l'
content=f'1 g 0 0 {width} {height} re f\n'
cells=[dict(name='subject',x=0),dict(name='explicit-h-Bstar',x=224),dict(name='flat',x=448)]
for c in cells:
 content+=f'q 1 0 0 1 {c["x"]} 0 cm\n1 g 0 G 12 w 0 J 0 j 10 M\n'
 if c['name']=='flat':content+='0 g\n'+''.join(f'{x} {y} {w} {h} re f\n' for x,y,w,h in open_stroke+closed_stroke)
 else:content+=contours+(' b*\n' if c['name']=='subject' else ' h B*\n')
 content+='Q\n'
content+='0 g 656 128 6 6 re f\n'
regions=[]
def add(name,rect,rgb,dx=0):
 x,y,w,h=rect;regions.append(dict(id=name,rect=[x+dx,y,w,h],rgb=rgb))
probes=[('earlier-open/absent-closing-edge',[22,40,4,32],white),('earlier-open/start-cap-corner',[20,20,2,2],white),('earlier-open/end-cap-corner',[20,90,2,2],white),('earlier-open/bottom',[40,20,32,8],black),('earlier-open/right',[84,40,8,32],black),('earlier-open/top',[40,84,32,8],black),('earlier-open/interior',[40,40,32,32],white),('current-closed/closing-edge',[124,40,8,32],black),('current-closed/start-join',[124,20,2,2],black),('current-closed/end-join',[124,90,2,2],black),('current-closed/bottom',[144,20,32,8],black),('current-closed/right',[188,40,8,32],black),('current-closed/top',[144,84,32,8],black),('current-closed/interior',[144,40,32,32],white),('between-contours',[104,40,8,32],white),('above',[24,104,168,8],white),('below',[24,4,168,8],white),('left-paper',[4,24,8,64],white),('right-paper',[208,24,8,64],white)]
for c in cells:
 for n,r,rgb in probes:add(c['name']+'/'+n,r,rgb,c['x'])
for n,r in [('top',[8,128,640,8]),('bottom',[8,136,640,4]),('left',[2,16,2,108]),('right',[666,16,4,108])]:add('page/'+n,r,white)
add('page/marker',[657,129,4,4],black)
o=dict(id='ISO-CURRENT-SUBPATH-CLOSE-01',width=width,height=height,coordinate_system='PDF bottom-left; exact opaque black/white interiors at least 2pt from relevant path edges',contract='b* equals h B*: only the current (last) open subpath is explicitly closed for stroking. Earlier open subpaths retain butt caps. Filling may implicitly close every subpath; that does not add earlier stroke segments.',math=dict(line_width=12,line_cap='butt',line_join='miter',miter_limit=10,earlier_open_stroke_rectangles=open_stroke,current_closed_stroke_rectangles=closed_stroke,flat_union_control=True),cells=cells,regions=regions)
objs=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Kids [3 0 R] /Count 1 >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {width} {height}] /CropBox [0 0 {width} {height}] /Resources << >> /Contents 4 0 R >>',stream(content)]
shapes=lambda rects:[dict(rect=r,rgb=black) for r in rects]
second_open=[[128,18,70,12],[186,18,12,76],[128,82,70,12]]
models={'literal-correct':shapes(open_stroke+closed_stroke),'close-every-subpath':shapes(open_stroke+[[18,18,12,76]]+closed_stroke),'leave-current-open':shapes(open_stroke+second_open),'close-earlier-instead':shapes(open_stroke+[[18,18,12,76]]+second_open)}
finish(dict(title='b star closes only current subpath',id='current-subpath-close',**{'class':'CurrentSubpathCloseTests'},method='CloseFillStrokeClosesOnlyCurrentSubpath',comment='8.5.3.1/8.5.2.1: b* closes only the current subpath before fill and stroke.',section='8.5.3.1'),objs,o,models)
