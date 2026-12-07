#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Original PDF corpus contributors
"""Original ordinary collinear cubic: user-distance dashes, no external data."""
from pathlib import Path
import json,hashlib,base64,re
P=Path(__file__).resolve().parent
ID='ISO-CUBIC-DASH-DISTANCE-01'
def sha(b):return hashlib.sha256(b).hexdigest()
def pdf():
 # Subject is an ordinary, strictly monotone, nonuniformly parameterized cubic.
 # Controls use a straight path and independently enumerated filled rectangles.
 c=b'''q
0 G 0 g 12 w 0 J [24 16] 8 d
24 72 m 32 72 48 72 144 72 c S
24 112 m 144 112 l S
24 26 16 12 re 56 26 24 12 re 96 26 24 12 re 136 26 8 12 re f
164 144 6 6 re f
Q
'''
 objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 184 160] /CropBox [0 0 184 160] /Resources << >> /Contents 4 0 R >>',b'<< /Length '+str(len(c)).encode()+b' >>\nstream\n'+c+b'endstream']
 out=bytearray(b'%PDF-1.7\n% Original MIT cubic dash-distance fixture\n');offs=[0]
 for i,o in enumerate(objs,1):offs.append(len(out));out.extend(f'{i} 0 obj\n'.encode()+o+b'\nendobj\n')
 start=len(out);out.extend(b'xref\n0 5\n0000000000 65535 f \n')
 for n in offs[1:]:out.extend(f'{n:010d} 00000 n \n'.encode())
 out.extend(f'trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode());return bytes(out)
def main():
 b=pdf();(P/'original.pdf').write_bytes(b)
 regions=[]
 def probe(name,x,y,w,h,black):regions.append(dict(id=name,rect=[x,y,w,h],rgb=[0,0,0] if black else [255,255,255]))
 # Literal probe ranges are inset 2pt from every on/off boundary and 2pt from stroke sides.
 for row,y in [('cubic',72),('straight',112),('flat',32)]:
  for i,(x,w) in enumerate([(26,12),(58,20),(98,20),(138,4)]):probe(f'{row}/on-{i}',x,y-4,w,8,True)
  for i,(x,w) in enumerate([(42,12),(82,12),(122,12)]):probe(f'{row}/gap-{i}',x,y-4,w,8,False)
  probe(row+'/left-bound',18,y-4,4,8,False);probe(row+'/right-bound',148,y-4,4,8,False)
  probe(row+'/above',26,y+8,116,3,False);probe(row+'/below',26,y-11,116,3,False)
 probe('orientation-marker',165,145,4,4,True)
 probe('paper-corner',4,4,8,8,False)
 o=dict(id=ID,license='MIT',clause='ISO 32000-1:2008 8.4.3.6; 8.5.2.2',width=184,height=160,coordinates='PDF points bottom-left',regions=regions,correct_on_distance_intervals=[[0,16],[32,56],[72,96],[112,120]],cubic_relative_x='24*t + 24*t*t + 72*t*t*t',scope='Dash positions measured along the geometric locus, independent of nonuniform cubic parameter t. No general curved-edge accuracy, upstream parity or unseen historical absence claim.')
 # Negative model charges user dash lengths against 120*t, then maps through x(t).
 def fx(t):return 24*t+24*t*t+72*t*t*t
 wrong_intervals=[(fx(a/120),fx(b/120)) for a,b in o['correct_on_distance_intervals']]
 def model(x,y,wrong):
  if 164<=x<170 and 144<=y<150:return True
  for row,cy in [('cubic',72),('straight',112),('flat',32)]:
   if cy-6<=y<cy+6:
    intervals=wrong_intervals if wrong and row=='cubic' else o['correct_on_distance_intervals']
    if any(a<=x-24<b for a,b in intervals):return True
  return False
 checks={}
 for dpi in [72,144]:
  s=dpi//72;count=bad=literal_bad=0;per=[]
  for r in regions:
   x,y,w,h=r['rect'];n=0
   for iy in range(y*s,(y+h)*s):
    for ix in range(x*s,(x+w)*s):
     expected=r['rgb']==[0,0,0];px=(ix+.5)/s;py=(iy+.5)/s
     literal_bad+=model(px,py,False)!=expected;n+=model(px,py,True)!=expected;count+=1
   bad+=n
   if n:per.append(dict(id=r['id'],wrong=n))
  assert literal_bad==0 and bad>0
  checks[str(dpi)]=dict(literal_wrong=literal_bad,wrong_uniform_t=bad,visits=count,wrong_regions=per)
 o['wrong_model_intervals']=wrong_intervals;o['model_checks']=checks
 ob=(json.dumps(o,indent=2)+'\n').encode();(P/'oracle.json').write_bytes(ob)
 manifest={'cases':[dict(id=ID,file='original.pdf',sha256=sha(b),dpis=[72,144],license='MIT',annotations='none',user_unit=1)]}
 (P/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 print(json.dumps(dict(pdf_bytes=len(b),pdf_sha256=sha(b),oracle_sha256=sha(ob),regions=len(regions),model_checks=checks),indent=2))
if __name__=='__main__':main()
