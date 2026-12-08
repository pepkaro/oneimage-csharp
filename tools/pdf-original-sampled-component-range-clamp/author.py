# SPDX-License-Identifier: MIT
"""Original sampled per-component Range clipping and independent controls."""
from author_support import *
C=json.loads((P/'config.json').read_text());black=[0,0,0];white=[255,255,255];blue=[0,0,255];cyan=[0,255,255];red=[255,0,0];yellow=[255,255,0];regions=[];content=[]
def add(n,r,c):regions.append(dict(id=n,rect=r,rgb=c))
def shape(r,c):return dict(rect=r,rgb=c)
def command(r,c):return ' '.join(str(v//255) for v in c)+' rg '+' '.join(map(str,r))+' re f'
ys=[24,72,120];tints=[0,1,0]
for panel,label in enumerate(['subject','direct','flat','unclipped']):
 x=panel*144
 for j,(y,t) in enumerate(zip(ys,tints)):
  expected=(yellow if t else red) if label=='unclipped' else (cyan if t else blue);frame=[x+16,y-8,112,32];inner=[x+24,y,96,16];content.append(command(frame,black))
  if label in ['subject','unclipped']:content.append(('/Subject' if label=='subject' else '/Raw')+f' cs {t} scn '+' '.join(map(str,inner))+' re f')
  elif label=='direct':content.append(('/Cyan' if t else '/Blue')+' cs 1 scn '+' '.join(map(str,inner))+' re f')
  else:content.append(command(inner,expected))
  for n,r,c in [('core',[x+28,y+4,88,8],expected),('left-frame',[x+18,y+2,4,12],black),('right-frame',[x+122,y+2,4,12],black),('bottom-frame',[x+28,y-6,88,4],black),('top-frame',[x+28,y+18,88,4],black),('outside-left',[x+4,y+2,8,12],white),('outside-right',[x+132,y+2,8,12],white),('outside-above',[x+24,y+28,96,8],white),('outside-below',[x+24,y-16,96,4],white)]:add(f'{label}/row{j}/{n}',r,c)
content.append(command([560,176,8,8],black));add('page/orientation',[562,178,4,4],black);add('page/bottom-left',[2,2,8,4],white);add('page/top-left',[2,180,8,8],white)
def model(colors):
 out=[]
 for y,v in zip(ys,colors):out += [shape([16,y-8,112,32],black),shape([24,y,96,16],v)]
 return out
models={'literal-correct':model([blue,cyan,blue]),'ignore-output-range':model([red,yellow,red]),'apply-first-component-range-to-all':model([black]*3),'clamp-raw-samples-before-decode':model([[0,0,1],[0,1,1],[0,0,1]])}
samples=bytes([255,0,0,255,255,0]);common='/FunctionType 0 /Domain [0 1] /Size [2] /BitsPerSample 8 /Order 1 /Decode [0 1 0 1 0 1]'
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 576 192] /Resources << /ColorSpace << /Subject [/Separation /OriginalRangeInk /DeviceRGB 5 0 R] /Blue [/Separation /OriginalBlueControl /DeviceRGB 6 0 R] /Cyan [/Separation /OriginalCyanControl /DeviceRGB 7 0 R] /Raw [/Separation /OriginalRawControl /DeviceRGB 8 0 R] >> >> /Contents 4 0 R >>',stream('\n'.join(content)),stream(samples,common+' /Range [0 0 0 1 1 1]'),'<< /FunctionType 2 /Domain [0 1] /Range [0 1 0 1 0 1] /C0 [0 0 1] /C1 [0 0 1] /N 1 >>','<< /FunctionType 2 /Domain [0 1] /Range [0 1 0 1 0 1] /C0 [0 1 1] /C1 [0 1 1] /N 1 >>',stream(samples,common+' /Range [0 1 0 1 0 1]')]
finish(dict(id=C['slug'],title='Sampled component Range clipping',**{'class':C['cls']},method=C['method'],comment='7.10.2/Table38: Decode precedes per-component output Range clipping.',section=C['section']),objects,dict(width=C['width'],height=C['height'],regions=regions),models)
dump(C['proof'],dict(license='MIT',iso=C['iso'],samples_rgb=[[255,0,0],[255,255,0]],decode=[0,1,0,1,0,1],subject_range=[0,0,0,1,1,1],subject_outputs=[[0,0,1],[0,1,1]],unclipped_range=[0,1,0,1,0,1],unclipped_outputs=[[1,0,0],[1,1,0]],basis='Table38 expressly permits Range lower=upper. Each decoded output is then clipped to its own interval: red becomes0 and blue becomes1; green varies normally. Complete ordinary two-sample table, no singleton dimension.',controls='Direct constant functions, independent flat RGB endpoints, and a matching broad-Range raw-function control. No rounding or color-management expectation.'))
