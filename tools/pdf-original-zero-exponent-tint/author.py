#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
from author_support import *
width,height=432,160
black=[0]*3;white=[255]*3
tints=[.25,.5,.75];patches=[[24,24,96,16],[24,64,96,16],[24,104,96,16]]
cells=[dict(name='subject',x=0,space='Zero'),dict(name='constant-control',x=144,space='Constant'),dict(name='flat',x=288,space=None)]
content=f'1 g 0 0 {width} {height} re f\n'
for c in cells:
 content+=f'q 1 0 0 1 {c["x"]} 0 cm\n'
 for t,(x,y,w,h) in zip(tints,patches):content+=(f'/{c["space"]} cs {t:g} scn ' if c['space'] else '0 g ')+f'{x} {y} {w} {h} re f\n'
 content+='Q\n'
content+='0 g 416 144 6 6 re f\n'
regions=[]
def add(n,rect,rgb,dx=0):
 x,y,w,h=rect;regions.append(dict(id=n,rect=[x+dx,y,w,h],rgb=rgb))
for c in cells:
 for i,(x,y,w,h) in enumerate(patches):
  add(c['name']+f'/tint-{i}/core',[x+4,y+4,w-8,h-8],black,c['x'])
  for n,rect in [('above',[28,y+20,88,4]),('below',[28,y-8,88,4]),('left',[12,y+2,8,12]),('right',[124,y+2,8,12])]:add(c['name']+f'/tint-{i}/'+n,rect,white,c['x'])
for n,rect in [('top',[8,144,400,8]),('bottom',[8,154,400,4]),('left',[4,18,4,116]),('right',[426,18,4,116])]:add('page/'+n,rect,white)
add('page/marker',[417,145,4,4],black)
o=dict(id='ISO-ZERO-EXPONENT-TINT-01',width=width,height=height,coordinate_system='PDF bottom-left; exact opaque black/white interiors at least 2pt from patch edges',contract='For positive tint inputs and a Type2 function with N0, x^0=1 so C0+x^N(C1-C0)=C1. A Separation alternate DeviceGray path must paint the black C1 for every tested positive input.',math=dict(inputs=tints,C0=[1],C1=[0],N=0,domain=[0,1],expected_alternate_components=[0,0,0],avoids_zero_to_zero=True,patches=patches,constant_control=dict(C0=[0],C1=[0],N=1)),cells=cells,regions=regions)
objs=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Kids [3 0 R] /Count 1 >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {width} {height}] /CropBox [0 0 {width} {height}] /Resources << /ColorSpace << /Zero [/Separation /OriginalZeroExponentInk /DeviceGray 5 0 R] /Constant [/Separation /OriginalConstantInk /DeviceGray 6 0 R] >> >> /Contents 4 0 R >>',stream(content),'<< /FunctionType 2 /Domain [0 1] /C0 [1] /C1 [0] /N 0 >>','<< /FunctionType 2 /Domain [0 1] /C0 [0] /C1 [0] /N 1 >>']
model=lambda values:[dict(rect=r,rgb=[v]*3) for r,v in zip(patches,values)]
models={'literal-correct':model([0,0,0]),'replace-N0-with-N1':model([191,128,64]),'use-input-tint-directly':model([64,128,191]),'return-C0':model([255,255,255])}
finish(dict(title='positive zero exponent Separation tint',id='zero-exponent-tint',**{'class':'ZeroExponentTintTests'},method='ZeroExponentTintUsesC1ForEveryPositiveInput',comment='7.10.3: zero exponent maps positive Separation tints to C1.',section='7.10.3'),objs,o,models)
dump('tint-proof.json',dict(inputs=tints,exponent=0,domain=[0,1],all_inputs_strictly_positive=True,literal_results=[1+t**0*(0-1) for t in tints],C0=[1],C1=[0],no_zero_to_zero_case=True,scope='Raster integration only; OnePDF already has a separate N0 arithmetic test.'))
