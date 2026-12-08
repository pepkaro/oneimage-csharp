# SPDX-License-Identifier: MIT
"""Original zero-opacity S consumption with n, isolated-zero and flat controls."""
from author_support import *
C=json.loads((P/'config.json').read_text());black=[0]*3;white=[255]*3;regions=[];content=[];allmodel=[]
def shape(r):return dict(rect=r,rgb=black)
for panel,label in enumerate(['subject','n-control','isolated-zero-control','flat']):
 x=panel*224;content.append('/Opaque gs 0 G 0 g 16 w 0 J 0 j 10 M [] 0 d')
 if label=='flat':content.append(f'0 g {x+128} 56 56 16 re f')
 else:
  content.append(f'/HiddenStroke gs {x+24} 64 m {x+80} 64 l '+('n' if label=='n-control' else 'S'))
  content.append('/Opaque gs')
  if label!='isolated-zero-control':content.append(f'{x+128} 64 m {x+184} 64 l S')
 if label!='isolated-zero-control':allmodel.append(shape([x+128,56,56,16]))
 probes=[('consumed-old-path',[x+32,60,40,8],white),('new-opaque-path',[x+136,60,40,8],white if label=='isolated-zero-control' else black),('between-paths',[x+96,56,16,16],white),('before-old-start',[x+12,60,8,8],white),('after-new-end',[x+192,60,8,8],white),('above',[x+24,84,160,8],white),('below',[x+24,36,160,8],white)]
 for n,r,c in probes:regions.append(dict(id=label+'/'+n,rect=r,rgb=c))
content.append('/Opaque gs 0 g 880 112 8 8 re f');allmodel.append(shape([880,112,8,8]));regions.append(dict(id='page/orientation',rect=[882,114,4,4],rgb=black))
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 896 128] /Resources << /ExtGState << /HiddenStroke 5 0 R /Opaque 6 0 R >> >> /Contents 4 0 R >>',stream('\n'.join(content)),'<< /Type /ExtGState /CA 0 /ca 1 /BM /Normal /AIS false >>','<< /Type /ExtGState /CA 1 /ca 1 /BM /Normal /AIS false >>']
correct=[shape([128,56,56,16])]
models={'literal-correct':correct,'skip-zero-opacity-S-without-ending-path':[shape([24,56,56,16])]+correct,'leave-stroke-alpha-zero-for-following-paint':[]}
finish(dict(title=C['title'],id=C['slug'],**{'class':C['cls']},method=C['method'],comment='8.5.3.1/8.5.2.1: zero-opacity S still consumes the current path.',section=C['section'],all_probe_model=allmodel),objects,dict(width=896,height=128,regions=regions),models)
dump(C['proof'],dict(license='MIT',iso=C['iso'],subject_sequence='/HiddenStroke gs A m/l S /Opaque gs B m/l S',path_A=[[24,64],[80,64]],path_B=[[128,64],[184,64]],stroke_width=16,cap='butt',old_stroke_rectangle=[24,56,56,16],new_stroke_rectangle=[128,56,56,16],controls=dict(n_control='Replace first S with n: path ends without painting, followed by explicit CA1 and B stroke.',isolated_zero_control='CA0 A S followed by CA1 but no second stroke: confirms that A is initially invisible independently of later path reuse.',flat='Independent opaque filled rectangle[800,56,56,16] in fourth cell; all guards white.'),basis='A path-painting operator concludes the path; after painting it is no longer defined (8.5.2.1/8.5.3.1). CA0 suppresses contribution to the image, not the S operator path-state transition. Explicit CA1 on the following stroke is separate state setup, performed only after the previous path ends.',novelty='Fill-at-zero consumption is already covered and receives no new credit. Earlier CA0 S case inserts a fill before the next opaque S; that fill consumes a retained degenerate line without exposing it. This original has adjacent S operations with no intervening paint/path-ending operation, so retained A is visibly stroked by the second S.',legality='All gs and line-state operators precede path construction or follow completed S/n. No state changes inside an unfinished path, q/Q tricks, undefined paths, fonts, external assets or malformed inputs.',scope='Only zero-opacity stroking path consumption is new. Basic alpha0 visibility, CA restoration, ordinary S/n consumption, cap geometry and prior fill-at-zero assertions get no additional credit.'))
