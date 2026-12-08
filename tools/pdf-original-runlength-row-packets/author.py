#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Independently authored ordinary RGB samples; no upstream asset or decoder recovery.
from author_support import *
width,height=480,144
white=[255,255,255];black=[0,0,0]
grid=[[white,black,black],[black,black,white],[white,black,white]]
raw=bytes(c for row in grid for rgb in row for c in rgb)
cross=bytes([254,255,245,0,251,255,254,0,254,255,128])
split=bytes([254,255,251,0,251,0,254,255,254,255,254,0,254,255,128])
def decode(data,row_bounded=False,off_by_one=False):
 out=bytearray();i=0;packets=[]
 while True:
  n=data[i];i+=1
  if n==128:assert i==len(data);break
  assert n>128
  count=257-n-(1 if off_by_one else 0);v=data[i];i+=1
  start=len(out)
  if row_bounded:count=min(count,9-(start%9))
  out.extend([v]*count);packets.append(dict(decoded_start=start,decoded_count=count,value=v))
 return bytes(out),packets
assert decode(cross)[0]==decode(split)[0]==raw and len(raw)==27
packets=decode(cross)[1];crossings=[dict(**p,row_boundary=b) for p in packets for b in [9,18] if p['decoded_start']<b<p['decoded_start']+p['decoded_count']]
assert len(crossings)==2
frame=[[10,18,6,100],[104,18,6,100],[10,18,100,6],[10,112,100,6]]
content=f'1 g 0 0 {width} {height} re f 0 g\n'
cells=[dict(name='subject',x=0,image='Cross'),dict(name='row-split',x=120,image='Split'),dict(name='raw',x=240,image='Raw'),dict(name='flat',x=360,image=None)]
for cell in cells:
 content+=f'q 1 0 0 1 {cell["x"]} 0 cm\n0 g\n'+''.join(f'{x} {y} {w} {h} re f\n' for x,y,w,h in frame)
 if cell['image']:content+=f'q 72 0 0 72 24 32 cm /{cell["image"]} Do Q\n'
 else:
  for r,row in enumerate(grid):
   for c,rgb in enumerate(row):content+=f'{rgb[0]/255:g} g {24+c*24} {32+(2-r)*24} 24 24 re f\n'
 content+='Q\n'
content+='0 g 464 128 6 6 re f\n'
regions=[]
def add(name,rect,rgb,dx=0):
 x,y,w,h=rect;regions.append(dict(id=name,rect=[x+dx,y,w,h],rgb=rgb))
for cell in cells:
 for r,row in enumerate(grid):
  for c,rgb in enumerate(row):add(f'{cell["name"]}/cell-{c}-{r}',[28+c*24,36+(2-r)*24,16,16],rgb,cell['x'])
 for name,rect in [('frame-left',[12,36,2,64]),('frame-right',[106,36,2,64]),('frame-bottom',[28,20,64,2]),('frame-top',[28,114,64,2])]:add(cell['name']+'/'+name,rect,black,cell['x'])
 for name,rect in [('gap-left',[18,36,4,64]),('gap-right',[98,36,4,64]),('gap-bottom',[28,26,64,4]),('gap-top',[28,106,64,4]),('above-paper',[24,122,72,4]),('below-paper',[24,8,72,4]),('left-paper',[2,36,4,64]),('right-paper',[114,36,4,64])]:add(cell['name']+'/'+name,rect,white,cell['x'])
for name,rect in [('top',[8,136,456,4]),('bottom',[8,2,456,4]),('left',[2,16,4,108]),('right',[474,16,4,108])]:add('page/'+name,rect,white)
add('page/marker',[465,129,4,4],black)
oracle=dict(id='ISO-RUNLENGTH-ROW-PACKETS-01',width=width,height=height,coordinate_system='PDF bottom-left x,y,width,height; opaque exact black/white interiors at least 2pt from paint edges',contract='RunLengthDecode is a byte stream. Repartitioning repeat packets at RGB scanline boundaries must not change sample rows or rendered cell positions.',math=dict(image_width=3,image_height=3,components=3,bpc=8,bytes_per_row=9,decoded_bytes=27,cell_points=24,image_rect=[24,32,72,72],source_rows_top_to_bottom=grid),cells=cells,regions=regions)
image='/Type /XObject /Subtype /Image /Width 3 /Height 3 /ColorSpace /DeviceRGB /BitsPerComponent 8 /Interpolate false'
objs=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Kids [3 0 R] /Count 1 >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {width} {height}] /CropBox [0 0 {width} {height}] /Resources << /XObject << /Cross 5 0 R /Split 6 0 R /Raw 7 0 R >> >> /Contents 4 0 R >>',stream(content),stream(cross,image+' /Filter /RunLengthDecode'),stream(split,image+' /Filter /RunLengthDecode'),stream(raw,image)]
def shapes(data):
 data=(data+bytes([255])*27)[:27]
 out=[dict(rect=r,rgb=black) for r in frame]
 for r in range(3):
  for c in range(3):out.append(dict(rect=[24+c*24,32+(2-r)*24,24,24],rgb=list(data[(r*3+c)*3:(r*3+c+1)*3])))
 return out
models={'literal-correct':shapes(raw),'clip-repeat-at-row-end':shapes(decode(cross,row_bounded=True)[0]),'repeat-count-one-short':shapes(decode(cross,off_by_one=True)[0])}
finish(dict(title='RunLength packet repartition across RGB scanlines',id='runlength-row-packets',**{'class':'RunLengthRowPacketTests'},method='RepeatPacketsMayCrossRgbScanlines',comment='7.4.5/8.9.3: RunLength packet boundaries do not reset RGB sample rows.',section='7.4.5'),objs,oracle,models)
dump('packet-proof.json',dict(raw_hex=raw.hex(),raw_sha256=H(raw),cross_encoded_hex=cross.hex(),split_encoded_hex=split.hex(),cross_packets=packets,strict_row_crossings=crossings,cross_and_row_split_decode_identically=True,eod_exact=True,negative_models='Hypothetical row clipping and off-by-one length models; all actual fixture streams are complete and valid.'))
