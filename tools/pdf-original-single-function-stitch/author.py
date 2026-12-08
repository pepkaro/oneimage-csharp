#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
from author_support import *
width,height=432,224;black=[0]*3;white=[255]*3
tints=[0,.125,.875,1];expected=[white,white,black,black];patches=[[24,y,96,16] for y in [24,72,120,168]];frames=[[16,y-8,112,32] for _,y,_,_ in patches]
cells=[dict(name='subject',x=0,space='Single'),dict(name='direct-function-control',x=144,space='Direct'),dict(name='flat',x=288,space=None)]
content=f'1 g 0 0 {width} {height} re f\n'
for c in cells:
 content+=f'q 1 0 0 1 {c["x"]} 0 cm\n'
 for i,(x,y,w,h) in enumerate(patches):
  content+=f'0 g 16 {y-8} 112 32 re f\n'
  content+=(f'/{c["space"]} cs {tints[i]:g} scn ' if c['space'] else f'{expected[i][0]/255:g} g ')+f'{x} {y} {w} {h} re f\n'
 content+='Q\n'
content+='0 g 416 208 6 6 re f\n'
regions=[]
def add(n,rect,rgb,dx=0):
 x,y,w,h=rect;regions.append(dict(id=n,rect=[x+dx,y,w,h],rgb=rgb))
for c in cells:
 for i,(x,y,w,h) in enumerate(patches):
  add(c['name']+f'/tint-{i}/core',[28,y+4,88,8],expected[i],c['x'])
  for n,r in [('frame-left',[18,y+2,4,12]),('frame-right',[122,y+2,4,12]),('frame-bottom',[28,y-6,88,4]),('frame-top',[28,y+18,88,4])]:add(c['name']+f'/tint-{i}/'+n,r,black,c['x'])
  for n,r in [('outside-left',[4,y+2,8,12]),('outside-right',[132,y+2,8,12]),('above-paper',[24,y+28,96,8]),('below-paper',[24,y-16,96,4])]:add(c['name']+f'/tint-{i}/'+n,r,white,c['x'])
for n,r in [('top',[8,208,400,8]),('bottom',[8,2,400,4]),('left',[2,16,2,188]),('right',[430,16,2,188])]:add('page/'+n,r,white)
add('page/marker',[417,209,4,4],black)
o=dict(id='ISO-SINGLE-FUNCTION-STITCH-01',width=width,height=height,coordinate_system='PDF bottom-left; exact opaque black/white interiors, ramp values deliberately avoided',contract='A Type3 stitching function may contain one child with an empty Bounds array. Its Encode maps the entire closed parent domain into that child domain, including both endpoints. This adds no credit for already tested Type2 non-normalization.',math=dict(parent_domain=[0,1],functions=1,bounds=[],encode=[2,3],child_domain=[2,3],child_C0=[10],child_C1=[6],child_N=1,child_range=[0,1],tints=tints,encoded_inputs=[2+t for t in tints],raw_child_results=[2-4*t for t in tints],clipped_results=[1,1,0,0],direct_control='Type2 with Domain[0 1], C0[2], C1[-2], N1, Range[0 1]'),cells=cells,regions=regions)
objs=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Kids [3 0 R] /Count 1 >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {width} {height}] /CropBox [0 0 {width} {height}] /Resources << /ColorSpace << /Single [/Separation /OriginalSingleStitchInk /DeviceGray 5 0 R] /Direct [/Separation /OriginalDirectFunctionInk /DeviceGray 7 0 R] >> >> /Contents 4 0 R >>',stream(content),'<< /FunctionType 3 /Domain [0 1] /Range [0 1] /Functions [6 0 R] /Bounds [] /Encode [2 3] >>','<< /FunctionType 2 /Domain [2 3] /Range [0 1] /C0 [10] /C1 [6] /N 1 >>','<< /FunctionType 2 /Domain [0 1] /Range [0 1] /C0 [2] /C1 [-2] /N 1 >>']
def model(colors,omit=False):
 out=[dict(rect=r,rgb=black) for r in frames]
 for r,rgb in zip(patches,colors):out.append(dict(rect=r,rgb=white if omit else rgb))
 return out
models={'literal-correct':model(expected),'treat-empty-Bounds-as-no-child':model(expected,omit=True),'ignore-single-child-Encode':model([white]*4),'use-input-without-function':model([black,black,white,white]),'fall-back-to-black':model([black]*4)}
finish(dict(title='single child stitching function with empty Bounds',id='single-function-stitch',**{'class':'SingleFunctionStitchTests'},method='SingleFunctionWithEmptyBoundsMapsWholeDomain',comment='7.10.4: a single-child stitch uses an empty Bounds array and full-domain Encode.',section='7.10.4'),objs,o,models)
dump('function-proof.json',dict(child_count=1,bounds_count=0,encode_count=2,parent_domain=[0,1],child_domain=[2,3],tints=tints,encoded_inputs=[2+t for t in tints],expected_components=[1,1,0,0],closed_domain_endpoints_tested=True,interior_points_tested=True,nonunit_Type2_semantics='Already covered by stock ShadingDomainRescalesT; no additional credit.',range_clipping_scope='Present for legal output components, not independently credited against downstream color clipping.'))
