#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
from author_support import *
width,height=512,160;black=[0]*3;white=[255]*3
frame=[[24,24,8,80],[96,24,8,80],[24,24,80,8],[24,96,80,8]]
window=[32,32,64,64]
cells=[dict(name='subject',x=0,kind='reflected-pattern'),dict(name='reflected-flat',x=128,kind='reflected-flat'),dict(name='plain-control',x=256,kind='plain-pattern'),dict(name='plain-flat',x=384,kind='plain-flat')]
def tile_rects(reflect,rotate=False,phase=0):
 out=[]
 for ox in range(phase,129,32):
  for oy in [32,64]:
   local=([[24,0,8,24],[8,0,16,8]] if reflect else [[0,0,8,24],[8,0,16,8]])
   if rotate:local=[[x,32-y-h,w,h] for x,y,w,h in local]
   for x,y,w,h in local:
    x+=ox;y+=oy;l=max(32,x);r=min(96,x+w);b=max(32,y);t=min(96,y+h)
    if l<r and b<t:out.append([l,b,r-l,t-b])
 return out
reflected=tile_rects(True);plain=tile_rects(False)
content=f'1 g 0 0 {width} {height} re f\n'
for c in cells:
 content+=f'q 1 0 0 1 {c["x"]} 0 cm\n'
 if c['kind'].endswith('pattern'):content+='/Pattern cs /'+('Reflect' if c['kind']=='reflected-pattern' else 'Plain')+' scn 32 32 64 64 re f\n'
 else:content+='0 g\n'+''.join(f'{x} {y} {w} {h} re f\n' for x,y,w,h in (reflected if c['kind']=='reflected-flat' else plain))
 content+='0 g\n'+''.join(f'{x} {y} {w} {h} re f\n' for x,y,w,h in frame)+'Q\n'
content+='0 g 496 144 6 6 re f\n'
regions=[]
def add(n,rect,rgb,dx=0):
 x,y,w,h=rect;regions.append(dict(id=n,rect=[x+dx,y,w,h],rgb=rgb))
for c in cells:
 reflected_cell=c['kind'].startswith('reflected')
 for row in range(2):
  for col in range(2):
   ox=32+col*32;oy=32+row*32
   probes=[('right-stem',[ox+26,oy+12,4,8],black if reflected_cell else white),('left-stem',[ox+2,oy+12,4,8],white if reflected_cell else black),('bottom-arm',[ox+12,oy+2,8,4],black),('middle',[ox+12,oy+12,8,8],white),('top-right',[ox+26,oy+26,4,4],white),('top-left',[ox+2,oy+26,4,4],white)]
   for n,r,rgb in probes:add(f'{c["name"]}/cell-{col}-{row}/'+n,r,rgb,c['x'])
 for n,r in [('frame-left',[26,40,4,48]),('frame-right',[98,40,4,48]),('frame-bottom',[40,26,48,4]),('frame-top',[40,98,48,4])]:add(c['name']+'/'+n,r,black,c['x'])
 for n,r in [('left-paper',[8,32,8,64]),('right-paper',[112,32,8,64]),('below-paper',[32,8,64,8]),('above-paper',[32,112,64,8])]:add(c['name']+'/'+n,r,white,c['x'])
for n,r in [('top',[8,144,480,8]),('bottom',[8,2,480,4]),('left',[2,16,4,124]),('right',[506,16,4,124])]:add('page/'+n,r,white)
add('page/marker',[497,145,4,4],black)
o=dict(id='ISO-TILING-PATTERN-REFLECTION-01',width=width,height=height,coordinate_system='PDF bottom-left; exact opaque black/white interiors at least 2pt from edges',contract='A negative-x pattern Matrix reflects the pattern cell artwork as well as its lattice. Positive XStep/YStep remain unchanged. This is distinct from negative tiling steps without an artwork reflection.',math=dict(cell_bbox=[0,0,32,32],matrix=[-1,0,0,1,0,0],steps=[32,32],cell_rectangles=[[0,0,8,24],[8,0,16,8]],reflected_flat_rectangles=reflected,window=window,panel_offsets=[0,128,256,384],phase_note='All panel offsets are four whole periods; page-anchored lattice phase is identical.'),cells=cells,regions=regions)
cell='0 g 0 0 8 24 re f 8 0 16 8 re f\n'
pattern='/Type /Pattern /PatternType 1 /PaintType 1 /TilingType 1 /BBox [0 0 32 32] /XStep 32 /YStep 32 /Resources << >>'
objs=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Kids [3 0 R] /Count 1 >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {width} {height}] /CropBox [0 0 {width} {height}] /Resources << /Pattern << /Reflect 5 0 R /Plain 6 0 R >> >> /Contents 4 0 R >>',stream(content),stream(cell,pattern+' /Matrix [-1 0 0 1 0 0]'),stream(cell,pattern+' /Matrix [1 0 0 1 0 0]')]
shapes=lambda rects:[dict(rect=r,rgb=black) for r in frame+rects]
models={'literal-correct':shapes(reflected),'leave-cell-unreflected':shapes(plain),'rotate-instead-of-reflect':shapes(tile_rects(True,rotate=True)),'half-period-phase-error':shapes(tile_rects(True,phase=16)),'omit-cell-paint':shapes([])}
finish(dict(title='tiling pattern matrix reflects artwork',id='tiling-pattern-reflection',**{'class':'TilingPatternReflectionTests'},method='PatternMatrixReflectionMirrorsCellArtwork',comment='8.7.2/8.7.3.1: negative-x pattern matrix reflects the cell artwork.',section='8.7.2'),objs,o,models)
dump('pattern-proof.json',dict(cell_rectangles=[[0,0,8,24],[8,0,16,8]],matrix=[-1,0,0,1,0,0],inverse_matrix=[-1,0,0,1,0,0],positive_steps=[32,32],physical_cell_rule='For interior x in a physical32-unit tile, source u=32-x; v=y. The stem is on the right after reflection.',flat_control=reflected,all_panel_offsets_multiple_of_period=True))
