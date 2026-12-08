# SPDX-License-Identifier: MIT
"""Original wide-cell tiling with disjoint artwork and flat periodic controls."""
from author_support import *
C=json.loads((P/'config.json').read_text());black=[0]*3;white=[255]*3;regions=[];content=[];full=[]
def add(n,r,c):regions.append(dict(id=n,rect=r,rgb=c))
def shape(r):return dict(rect=r,rgb=black)
def lattice(origin,step,phase,skip_first=False):
 return [shape([origin+phase+col*step,16+row*16,4,8]) for row in range(5) for col in range(96//step) if not(skip_first and col==0)]
for panel,(label,step,phase) in enumerate([('subject',8,2),('compact',8,2),('wide-step',16,10),('flat',8,2)]):
 x=panel*144+16
 if label=='flat':content.append('0 g '+' '.join(' '.join(map(str,r['rect']))+' re f' for r in lattice(x,step,phase)))
 else:content.append(f'/Pattern cs /'+{'subject':'P0','compact':'P1','wide-step':'P2'}[label]+f' scn {x} 16 96 80 re f')
 full+=lattice(x,step,phase)
 for row in range(5):
  y=16+row*16
  for col in range(96//step):
   a=x+col*step
   add(f'{label}/row{row}/col{col}/ink',[a+phase+1,y+2,2,4],black)
   # For the wide16-point lattice the blank part precedes the motif; otherwise it straddles the8-point cell boundary.
   add(f'{label}/row{row}/col{col}/gap',[a+4 if step==16 else a+7,y+2,2,4],white)
  add(f'{label}/row{row}/vertical-gap',[x+4,y+10,88,4],white)
 for n,r in [('left',[x-12,20,8,72]),('right',[x+100,20,8,72]),('below',[x+4,4,88,8]),('above',[x+4,100,88,8])]:add(label+'/outside-'+n,r,white)
content.append('0 g 560 112 8 8 re f');full.append(shape([560,112,8,8]));add('page/orientation',[562,114,4,4],black);add('page/bottom-left',[2,2,8,8],white);add('page/top-left',[2,116,8,8],white)
models={'literal-correct':lattice(16,8,2),'use-BBox-width-as-XStep':lattice(16,16,10),'discard-artwork-beyond-first-step':[],'omit-neighbor-cell-at-paint-left':lattice(16,8,2,True),'translate-motif-to-step-origin':lattice(16,8,0)}
def pattern(bw,step,motif):return stream(f'0 g {motif} 0 4 8 re f',f'/Type /Pattern /PatternType 1 /PaintType 1 /TilingType 2 /BBox [0 0 {bw} 8] /XStep {step} /YStep 16 /Matrix [1 0 0 1 0 0] /Resources << >>')
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 576 128] /Resources << /Pattern << /P0 5 0 R /P1 6 0 R /P2 7 0 R >> >> /Contents 4 0 R >>',stream('\n'.join(content)),pattern(16,8,10),pattern(8,8,2),pattern(16,16,10)]
finish(dict(id=C['slug'],title='Tiling BBox wider than step',**{'class':C['cls']},method=C['method'],comment='8.7.3.1: artwork within BBox but beyond XStep remains in the tiling lattice.',section=C['section'],all_probe_model=full),objects,dict(width=C['width'],height=C['height'],regions=regions),models)
dump(C['proof'],dict(license='MIT',iso=C['iso'],subject=dict(bbox=[0,0,16,8],step=[8,16],motif=[10,0,4,8],matrix=[1,0,0,1,0,0],tiling_type=2,resources='explicit empty dictionary'),compact_control=dict(bbox=[0,0,8,8],step=[8,16],motif=[2,0,4,8]),wide_step_control=dict(bbox=[0,0,16,8],step=[16,16],motif=[10,0,4,8]),equivalence='10+8k=2+8(k+1), so the subject lattice equals the compact2..6 motif lattice. BBox clips a cell but does not replace XStep as its lattice interval.',nonoverlap_proof='Painted x intervals[10+8k,14+8k] have width4 and a4-point horizontal gap. Painted y intervals[16j,16j+8] have an8-point vertical gap. Only bounding boxes overlap; no painted figures on adjacent tiles overlap, satisfying8.7.3.1 guidance. Paint order is irrelevant.',controls='Compact-cell period8, wide-cell period16 and independently filled flat rectangles; all black/white interiors and white paint-boundary guards are fixed before capture.',scope='Only BBox wider than XStep with disjoint artwork beyond the first step. Existing equal-step, larger-step gaps, negative steps, matrix reflection and parser metadata assertions get no duplicate credit.'))
