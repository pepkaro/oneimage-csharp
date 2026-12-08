# SPDX-License-Identifier: MIT
# Original geometry and independent analytic flat controls; no external assets.
from pathlib import Path
import json,hashlib,base64,re
p=Path(__file__).resolve().parent
h=lambda b:hashlib.sha256(b).hexdigest()
ID='ISO-CLIP-IMPLICIT-CLOSURE-STROKE-01'
W,H=480,128
ops=['1 1 1 rg 0 0 480 128 re f']
regions=[]
probes=[('fill',(30,30,60,52),'red'),('closing-edge',(19,34,3,44),'left'),('bottom-stroke',(30,19,56,3),'black'),('right-stroke',(97,30,3,52),'black'),('top-stroke',(30,89,56,3),'black'),('outside-left',(8,20,6,70),'white'),('outside-right',(105,30,6,52),'white'),('above',(30,99,60,8),'white'),('below',(30,8,60,6),'white'),('left-inner',(25,32,3,48),'red'),('start-side',(19,25,3,5),'left')]
for panel,(name,closed,flat) in enumerate([('open-WS',False,False),('closed-hWS',True,False),('flat-open',False,True),('flat-closed',True,True)]):
 x=120*panel;ops.append(f'q 1 0 0 1 {x} 0 cm')
 if not flat:
  ops+=['0 0 0 RG 12 w 0 J 0 j 10 M','24 24 m 96 24 l 96 88 l 24 88 l'+(' h' if closed else '')+' W S','1 0 0 rg 0 0 120 128 re f']
 else:
  ops+=['1 0 0 rg 24 24 72 64 re f','0 0 0 rg']
  rects=[(24,18,78,6),(96,18,6,76),(24,88,78,6)]
  if closed:rects=[(18,18,84,6),(96,18,6,76),(18,88,84,6),(18,18,6,76)]
  for a,b,c,d in rects:ops.append(f'{a} {b} {c} {d} re f')
 ops.append('Q')
 for n,(a,b,c,d),color in probes:
  if color=='left':color='black' if closed else 'white'
  rgb={'red':[255,0,0],'black':[0,0,0],'white':[255,255,255]}[color]
  regions.append(dict(id=name+'/'+n,rect=[x+a,b,c,d],rgb=rgb))
content=('\n'.join(ops)+'\n').encode()
objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {W} {H}] /CropBox [0 0 {W} {H}] /Resources << >> /Contents 4 0 R >>'.encode(),f'<< /Length {len(content)} >>\nstream\n'.encode()+content+b'endstream']
pdf=bytearray(b'%PDF-1.7\n% Original MIT open clipping enclosure versus stroke\n');offsets=[0]
for i,o in enumerate(objects,1):offsets.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+o+b'\nendobj\n'
xref=len(pdf);pdf+=f'xref\n0 {len(objects)+1}\n0000000000 65535 f \n'.encode()
for off in offsets[1:]:pdf+=f'{off:010d} 00000 n \n'.encode()
pdf+=f'trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode();(p/'original.pdf').write_bytes(pdf)
# Independent pointwise models, not another PDF renderer. Points are pixel centers.
def model(panel,x,y,wrong=None):
 closed=panel in [1,3]
 if wrong=='close-stroke' and panel==0:closed=True
 inside=24<=x<96 and 24<=y<88
 stroke=(24<=x<102 and (18<=y<30 or 82<=y<94)) or (90<=x<102 and 18<=y<94)
 if closed:stroke=stroke or (18<=x<30 and 18<=y<94)
 if wrong=='clip-before-stroke' and panel in [0,1]:stroke=stroke and inside
 if wrong=='ignore-clip' and panel in [0,1]:return [255,0,0]
 if inside:return [255,0,0]
 return [0,0,0] if stroke else [255,255,255]
checks=[]
for wrong in [None,'close-stroke','clip-before-stroke','ignore-clip']:
 counts=[]
 for scale in [1,2]:
  bad=0
  for r in regions:
   x,y,w,hh=r['rect'];panel=x//120
   for yy in range(y*scale,(y+hh)*scale):
    for xx in range(x*scale,(x+w)*scale):
     bad+=model(panel,(xx+.5)/scale-panel*120,(yy+.5)/scale,wrong)!=r['rgb']
  counts.append(bad)
 if wrong is None:assert counts==[0,0]
 else:assert min(counts)>0;checks.append(dict(model=wrong,wrong_pixel_visits_72_144=counts))
visits=sum(r['rect'][2]*r['rect'][3] for r in regions)
oracle=dict(id=ID,width=W,height=H,coordinate_system='PDF bottom-left points; rect x,y,width,height; no antialiased edge samples',regions=regions,tolerance=0,visits_72=visits,models=checks,contract='W encloses the open three-segment contour for clipping without adding its implicit left edge to S. Explicit h W S closes that stroke. Subsequent red fill sees the new clip; the stroke sees the old clip.')
(p/'oracle.json').write_text(json.dumps(oracle,indent=2)+'\n')
(p/'manifest.json').write_text(json.dumps(dict(cases=[dict(id=ID,file='original.pdf',sha256=h(pdf),dpis=[72,144],license='MIT',annotations='none',user_unit=1)]),indent=2)+'\n')
t=(p/'ImageComponentDecodeMatteCalibrationTests.cs').read_text()
t=t.replace('ImageComponentDecodeMatteCalibrationTests','ClipImplicitClosureStrokeTests').replace('ImageComponentDecodePrecedesMatteRemoval','ClipEnclosureDoesNotAddAClosingStroke').replace('11.6.5.3','8.5.4').replace('304 * scale','480 * scale').replace('176 * scale','128 * scale').replace('9968',str(visits)).replace('image-decode-matte-calibrated','clip-implicit-closure-stroke')
t=re.sub(r'private const string Pdf = "[^"]*";',f'private const string Pdf = "{base64.b64encode(pdf).decode()}";',t)
ob=(p/'oracle.json').read_bytes();t=re.sub(r'private const string Oracle = "[^"]*";',f'private const string Oracle = "{base64.b64encode(ob).decode()}";',t)
t=re.sub(r'Decode\(Pdf, "[^"]*"\)',f'Decode(Pdf, "{h(pdf)}")',t);t=re.sub(r'Decode\(Oracle, "[^"]*"\)',f'Decode(Oracle, "{h(ob)}")',t)
t=t.replace('// ISO 32000-1:2008 8.5.4: preblend inversion uses parent color components after Decode.','// ISO 32000-1:2008 8.5.4 and 8.5.3.2: clip enclosure does not close an open stroke.')
(p/'ClipImplicitClosureStrokeTests.cs').write_text(t)
print(json.dumps(dict(id=ID,pdf_bytes=len(pdf),pdf_sha256=h(pdf),oracle_sha256=h(ob),source_sha256=h(t.encode()),regions=len(regions),visits_72_144=[visits,visits*4],models=checks),indent=2))
