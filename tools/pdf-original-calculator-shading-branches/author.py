# SPDX-License-Identifier: MIT
# Original MIT page/function data and independently enumerated geometry.
from pathlib import Path
import json,hashlib,base64,re
p=Path(__file__).resolve().parent;h=lambda b:hashlib.sha256(b).hexdigest()
ID='ISO-CALCULATOR-SHADING-BRANCH-01';W,H=672,128
program=b'{ dup 0.25 lt { pop 0 } { 0.75 lt { 1 } { 0 } ifelse } ifelse }'
content=b'''1 g 0 0 672 128 re f
q 16 24 192 64 re W n /Calc sh Q
q 1 0 0 1 224 0 cm 16 24 192 64 re W n /Stitch sh Q
q 1 0 0 1 448 0 cm 0 g 16 24 192 64 re f 1 g 64 24 96 64 re f Q
'''
def stream(attrs,data):return f'<< {attrs} /Length {len(data)} >>\nstream\n'.encode()+data+b'\nendstream'
constant=lambda v:f'<< /FunctionType 2 /Domain [0 1] /C0 [{v}] /C1 [{v}] /N 1 >>'
objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 672 128] /CropBox [0 0 672 128] /Resources << /Shading << /Calc 5 0 R /Stitch 6 0 R >> >> /Contents 4 0 R >>',stream('',content),b'<< /ShadingType 2 /ColorSpace /DeviceGray /Coords [16 24 208 24] /Domain [0 1] /Function 7 0 R /Extend [false false] >>',b'<< /ShadingType 2 /ColorSpace /DeviceGray /Coords [16 24 208 24] /Domain [0 1] /Function 8 0 R /Extend [false false] >>',stream('/FunctionType 4 /Domain [0 1] /Range [0 1]',program),('<< /FunctionType 3 /Domain [0 1] /Range [0 1] /Bounds [0.25 0.75] /Encode [0 1 0 1 0 1] /Functions ['+' '.join(constant(v) for v in [0,1,0])+'] >>').encode()]
pdf=bytearray(b'%PDF-1.7\n% Original MIT calculator shading branch controls\n');offs=[]
for i,o in enumerate(objs,1):offs.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+o+b'\nendobj\n'
x=len(pdf);pdf+=b'xref\n0 9\n0000000000 65535 f \n'
for off in offs:pdf+=f'{off:010d} 00000 n \n'.encode()
pdf+=f'trailer\n<< /Size 9 /Root 1 0 R >>\nstartxref\n{x}\n%%EOF\n'.encode();(p/'original.pdf').write_bytes(pdf)
# Literal interior intervals; full bands are independently defined above by rectangles.
local=[('left-black',[24,32,32,48],0),('middle-white',[76,32,72,48],255),('right-black',[172,32,28,48],0),('left-guard',[4,32,6,48],255),('right-guard',[212,32,6,48],255),('below-guard',[24,8,176,8],255),('above-guard',[24,100,176,8],255)]
regions=[]
for i,name in enumerate(['calculator','stitching-control','flat-control']):
 for n,r,v in local:
  regions.append(dict(id=name+'/'+n,rect=[r[0]+224*i,*r[1:]],rgb=[v]*3))
models=[]
for wrong in ['constant-black','constant-white','inverted-branches']:
 counts=[]
 for s in [1,2]:
  bad=0
  for r in regions:
   if not r['id'].startswith('calculator/') or 'guard' in r['id']:continue
   expected=r['rgb'][0];actual=0 if wrong=='constant-black' else 255 if wrong=='constant-white' else 255-expected
   if actual!=expected:bad+=r['rect'][2]*r['rect'][3]*s*s
  counts.append(bad)
 assert min(counts)>0;models.append(dict(model=wrong,scope='calculator panel only; controls unchanged',wrong_pixel_visits_72_144=counts))
visits=sum(r['rect'][2]*r['rect'][3] for r in regions)
o=dict(id=ID,width=W,height=H,coordinate_system='PDF bottom-left points; x,y,width,height; interior guards away from discontinuities and clip edges',program=program.decode(),intervals=[dict(domain=[0,.25],right_open=True,gray=0),dict(domain=[.25,.75],right_open=True,gray=1),dict(domain=[.75,1],right_open=False,gray=0)],regions=regions,tolerance=0,visits_72=visits,models=models,contract='Nested legal ifelse in a Type4 calculator function controls Type2 axial shading paint. Type3 stitching and flat controls match. No quantization, discontinuity-edge or semantic-parser coverage claim.')
(p/'oracle.json').write_text(json.dumps(o,indent=2)+'\n');ob=(p/'oracle.json').read_bytes()
(p/'manifest.json').write_text(json.dumps(dict(cases=[dict(id=ID,file='original.pdf',sha256=h(pdf),dpis=[72,144],license='MIT',annotations='none',user_unit=1)]),indent=2)+'\n')
t=(p/'author-template.cs.txt').read_text().replace('ClipImplicitClosureStrokeTests','CalculatorShadingBranchTests').replace('ClipEnclosureDoesNotAddAClosingStroke','CalculatorBranchesMatchStitchingAndFlatBands').replace('480 * scale','672 * scale').replace('21900',str(visits)).replace('clip-implicit-closure-stroke','calculator-shading-branches').replace('Trait("Section", "8.5.4")','Trait("Section", "7.10.5")')
t=t.replace('// ISO 32000-1:2008 8.5.4 and 8.5.3.2: clip enclosure does not close an open stroke.','// ISO 32000-1:2008 7.10.5 and 8.7.4.5.3: calculator branches control axial shading paint.')
for var,b in [('Pdf',pdf),('Oracle',ob)]:
 t=re.sub(r'private const string '+var+r' = "[^"]*";',f'private const string {var} = "{base64.b64encode(b).decode()}";',t)
 t=re.sub(r'Decode\('+var+r', "[^"]*"\)',f'Decode({var}, "{h(b)}")',t)
(p/'CalculatorShadingBranchTests.cs').write_text(t)
print(json.dumps(dict(id=ID,pdf_bytes=len(pdf),pdf_sha256=h(pdf),oracle_sha256=h(ob),source_sha256=h(t.encode()),regions=len(regions),visits_72_144=[visits,visits*4],models=models),indent=2))
