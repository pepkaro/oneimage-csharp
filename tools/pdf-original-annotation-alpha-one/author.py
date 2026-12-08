# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Original PDF corpus contributors
"""Original static normal-appearance alpha boundary with independent opaque geometry."""
from author_support import *
C=json.loads((P/'config.json').read_text());black=[0,0,0];white=[255,255,255]
regions=[];all_model=[]
def L(dx):
 return [dict(rect=[dx,40,64,8],rgb=black),dict(rect=[dx,48,8,24],rgb=black)]
def probes(name,dx,visible):
 for n,rect,rgb in [('foot',[dx+12,42,48,4],black if visible else white),('stem',[dx+2,52,4,16],black if visible else white),('inside-gap',[dx+16,52,40,16],white),('above',[dx,76,64,4],white),('below',[dx,32,64,4],white),('left',[dx-8,42,4,24],white),('right',[dx+68,42,4,24],white)]:
  regions.append(dict(id=name+'/'+n,rect=rect,rgb=rgb))
for name,dx,visible in [('subject',16,True),('flat-control',144,True),('opaque-form-control',272,True),('zero-alpha-form-control',400,False)]:
 probes(name,dx,visible)
 if visible:all_model.extend(L(dx))
# Independent direct paths precede ca0; the AP stream is also used as ordinary Forms.
ops=['0 g 144 40 64 8 re f 144 48 8 24 re f','q 1 0 0 1 272 40 cm /APForm Do Q','0 g 496 96 8 8 re f','/Zero gs','q 1 0 0 1 400 40 cm /APForm Do Q','0 g 496 16 8 8 re f']
all_model.append(dict(rect=[496,96,8,8],rgb=black))
for n,rect,rgb in [('orientation',[498,98,4,4],black),('terminal-alpha-active',[498,18,4,4],white),('upper-paper',[8,88,472,4],white),('lower-paper',[8,12,472,4],white)]:
 regions.append(dict(id='page/'+n,rect=rect,rgb=rgb))
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {C["width"]} {C["height"]}] /Resources << /XObject << /APForm 5 0 R >> /ExtGState << /Zero 6 0 R >> >> /Contents 4 0 R /Annots [7 0 R] >>',stream('\n'.join(ops)+'\n'),stream('0 g 0 0 64 8 re f 0 8 8 24 re f\n','/Type /XObject /Subtype /Form /FormType 1 /BBox [0 0 64 32] /Matrix [1 0 0 1 0 0] /Resources << >>'),'<< /Type /ExtGState /ca 0 >>','<< /Type /Annot /Subtype /Stamp /P 3 0 R /Rect [16 40 80 72] /F 4 /Border [0 0 0] /AP << /N 5 0 R >> >>']
finish(dict(title=C['title'],id=C['slug'],**{'class':C['cls']},method=C['method'],section=C['section'],comment='12.5.5: normal annotation appearance composites at alpha one after terminal page ca zero.',all_probe_model=all_model),objects,dict(width=C['width'],height=C['height'],regions=regions),{'literal-correct':L(16),'inherit-terminal-page-ca-zero':[],'paint-whole-appearance-bbox':[dict(rect=[16,40,64,32],rgb=black)]})
dump(C['proof'],dict(license='MIT',clause='ISO32000-1:2008 12.5.5 printed p388',page_terminal_state=dict(ca=0),appearance=dict(subtype='Stamp',AP='N',BBox=[0,0,64,32],Rect=[16,40,80,72],Matrix=[1,0,0,1,0,0],Group='omitted: implicit non-isolated non-knockout',composite_alpha=1,composite_blend='Normal',composite_soft_mask='None'),controls=['independently authored opaque flat L','same AP Form under default page alpha','same AP Form under page ca0','following page rectangle under ca0 remains invisible'],minimum_probe_margin_points=2,scope='One annotation-alpha compositing boundary. No generated AP, font, image, clipping-state, blend-mode or soft-mask experiment. No new AP fitting, visibility, basic Form alpha or decoder credit.'))
