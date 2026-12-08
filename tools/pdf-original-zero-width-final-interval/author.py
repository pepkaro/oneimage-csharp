# SPDX-License-Identifier: MIT
"""Original endpoint-only final stitching interval, no external assets."""
from author_support import *
C=json.loads((P/'config.json').read_text());black=[0,0,0];white=[255,255,255]
regions=[];content=[];models={}
def add(n,r,c):regions.append(dict(id=n,rect=r,rgb=c))
def shape(r,c):return dict(rect=r,rgb=c)
def command(r,c):return ('0 g ' if c==black else '1 g ')+' '.join(map(str,r))+' re f'
for panel,label in enumerate(['subject','direct','flat']):
 x=panel*144
 for j,(y,tint,rgb) in enumerate([(24,'.25',black),(72,'.75',black),(120,'1',white)]):
  frame=[x+16,y-8,112,32];inner=[x+24,y,96,16]
  content.append(command(frame,black))
  if label=='subject':content.append('/Final cs '+tint+' scn '+' '.join(map(str,inner))+' re f')
  elif label=='direct':content.append(('/Black cs 1 scn ' if rgb==black else '/White cs 1 scn ')+' '.join(map(str,inner))+' re f')
  else:content.append(command(inner,rgb))
  for n,r,c in [('core',[x+28,y+4,88,8],rgb),('left-frame',[x+18,y+2,4,12],black),('right-frame',[x+122,y+2,4,12],black),('bottom-frame',[x+28,y-6,88,4],black),('top-frame',[x+28,y+18,88,4],black),('outside-left',[x+4,y+2,8,12],white),('outside-right',[x+132,y+2,8,12],white),('outside-above',[x+24,y+28,96,8],white),('outside-below',[x+24,y-16,96,4],white)]:add(f'{label}/row{j}/{n}',r,c)
content.append(command([416,176,8,8],black));add('page/orientation',[418,178,4,4],black);add('page/bottom-left',[2,2,8,4],white);add('page/top-left',[2,180,8,8],white)
def model(values):
 out=[]
 for y,v in zip([24,72,120],values):out += [shape([16,y-8,112,32],black),shape([24,y,96,16],v)]
 return out
models={'literal-correct':model([black,black,white]),'fall-through-to-previous-child':model([black]*3),'encode-final-end-instead-of-start':model([black]*3),'use-final-child-for-all-inputs':model([white]*3)}
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 432 192] /Resources << /ColorSpace << /Final [/Separation /OriginalFinalIntervalInk /DeviceGray 5 0 R] /Black [/Separation /OriginalDirectBlackInk /DeviceGray 6 0 R] /White [/Separation /OriginalDirectWhiteInk /DeviceGray 8 0 R] >> >> /Contents 4 0 R >>',stream('\n'.join(content)),'<< /FunctionType 3 /Domain [0 1] /Range [0 1] /Functions [6 0 R 7 0 R] /Bounds [1] /Encode [0 1 1 0] >>','<< /FunctionType 2 /Domain [0 1] /Range [0 1] /C0 [0] /C1 [0] /N 1 >>','<< /FunctionType 2 /Domain [0 1] /Range [0 1] /C0 [0] /C1 [1] /N 1 >>','<< /FunctionType 2 /Domain [0 1] /Range [0 1] /C0 [1] /C1 [1] /N 1 >>']
finish(dict(id=C['slug'],title='Final zero width stitching interval',class_=C['cls'],**{'class':C['cls']},method=C['method'],comment='7.10.4: final bound equal to Domain end uses final Encode start.',section=C['section']),objects,dict(width=432,height=192,regions=regions),models)
dump('function-proof.json',dict(license='MIT',iso=C['iso'],domain=[0,1],bounds=[1],encode=[0,1,1,0],inputs=[.25,.75,1],expected_child=[0,0,1],expected_child_input=[.25,.75,1],expected_gray=[0,0,1],basis='The final zero-width interval includes x=Domain1, and its encoded input is Encode2i=1. The two preceding interior inputs use the constant-black first child.',controls='Direct constant Separation functions and independent filled rectangles; black frame and exterior white guards.'))
