# SPDX-License-Identifier: MIT
# New original MIT two-input tint data, PDF and independent flat/endpoint oracle.
from pathlib import Path
import json,hashlib,base64,re
p=Path(__file__).resolve().parent;h=lambda b:hashlib.sha256(b).hexdigest();ID='ISO-DEVICEN-SAMPLED-CORNERS-01';W,H=304,176
inputs=[(0,0),(1,0),(0,1),(1,1)];rgb=[(0,0,0),(255,0,0),(0,255,0),(255,255,255)];samples=bytes(c for color in rgb for c in color)
ops=['1 1 1 rg 0 0 304 176 re f','0 0 1 rg 8 96 280 64 re f 8 16 280 64 re f'];regions=[]
for row,y in enumerate([104,24]):
 name='devicen' if row==0 else 'flat'
 for i,((a,b),color) in enumerate(zip(inputs,rgb)):
  x=16+72*i
  if row==0:ops.append(f'/DN cs {a} {b} scn {x} {y} 48 48 re f')
  else:ops.append(f'{color[0]//255} {color[1]//255} {color[2]//255} rg {x} {y} 48 48 re f')
  regions.append(dict(id=f'{name}/corner-{a}-{b}',rect=[x+8,y+8,32,32],rgb=list(color)))
  for label,r in [('left',[x-6,y+12,3,24]),('right',[x+51,y+12,3,24]),('bottom',[x+12,y-6,24,3]),('top',[x+12,y+51,24,3])]:regions.append(dict(id=f'{name}/corner-{a}-{b}-{label}-guard',rect=r,rgb=[0,0,255]))
ops.append('0 g 292 164 6 6 re f')
for name,r,color in [('left-page',[1,4,4,168],[255]*3),('right-page',[299,4,4,168],[255]*3),('row-gap',[8,84,280,8],[255]*3),('orientation',[293,165,4,4],[0]*3),('above',[8,164,280,8],[255]*3),('below',[8,4,280,8],[255]*3)]:regions.append(dict(id=name,rect=r,rgb=color))
content=('\n'.join(ops)+'\n').encode()
def stream(attrs,data):return f'<< {attrs} /Length {len(data)} >>\nstream\n'.encode()+data+b'\nendstream'
objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 304 176] /CropBox [0 0 304 176] /Resources << /ColorSpace << /DN [/DeviceN [/OriginalGreenInk /OriginalRedInk] /DeviceRGB 5 0 R] >> >> /Contents 4 0 R >>',stream('',content),stream('/FunctionType 0 /Domain [0 1 0 1] /Range [0 1 0 1 0 1] /Size [2 2] /BitsPerSample 8 /Order 1 /Encode [0 1 0 1] /Decode [0 1 0 1 0 1]',samples)]
pdf=bytearray(b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n% Original MIT DeviceN sampled RGB endpoint controls\n');offs=[]
for i,o in enumerate(objs,1):offs.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+o+b'\nendobj\n'
x=len(pdf);pdf+=b'xref\n0 6\n0000000000 65535 f \n'
for off in offs:pdf+=f'{off:010d} 00000 n \n'.encode()
pdf+=f'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n{x}\n%%EOF\n'.encode();(p/'original.pdf').write_bytes(pdf)
# Four endpoint tuples are literal. Wrong models alter only target interiors.
models=[]
for name in ['transpose-input-axes','ignore-second-input','planar-output-storage','omit-paint']:
 bad=0
 for i,(a,b) in enumerate(inputs):
  actual=rgb[b+2*a] if name=='transpose-input-axes' else rgb[a] if name=='ignore-second-input' else tuple(samples[k*4+i] for k in range(3)) if name=='planar-output-storage' else (0,0,255)
  if actual!=rgb[i]:bad+=32*32
 assert bad>0;models.append(dict(model=name,scope='four DeviceN endpoint interiors only; flat and guard controls unchanged',wrong_pixel_visits_72_144=[bad,4*bad]))
visits=sum(r['rect'][2]*r['rect'][3] for r in regions);o=dict(id=ID,width=W,height=H,coordinate_system='PDF bottom-left x,y,width,height; exact primary/white/black/blue interiors, >=2pt guard margins',input_corners=[list(v) for v in inputs],sample_tuples_rgb=[list(v) for v in rgb],sample_bytes_hex=samples.hex(),sample_index='first input varies fastest: i=a+2*b; each sample stores consecutive RGB outputs',regions=regions,tolerance=0,visits_72=visits,models=models,contract='DeviceN two-input sampled tintTransform maps four corners through DeviceRGB alternate space, matching independent flat RGB cells. Endpoint integration only; no interpolation, spot-plate or separate sampled-function parser credit.')
(p/'oracle.json').write_text(json.dumps(o,indent=2)+'\n');ob=(p/'oracle.json').read_bytes();(p/'manifest.json').write_text(json.dumps(dict(cases=[dict(id=ID,file='original.pdf',sha256=h(pdf),dpis=[72,144],license='MIT',annotations='none',user_unit=1)]),indent=2)+'\n')
t=(p/'author-template.cs.txt').read_text().replace('CalculatorShadingBranchTests','DeviceNSampledTintTests').replace('CalculatorBranchesMatchStitchingAndFlatBands','SampledDeviceNTintsMatchFlatEndpointControls').replace('672 * scale','304 * scale').replace('128 * scale','176 * scale').replace('29184',str(visits)).replace('calculator-shading-branches','devicen-sampled-tints').replace('Trait("Section", "7.10.5")','Trait("Section", "8.6.6.5")');t=t.replace('// ISO 32000-1:2008 7.10.5 and 8.7.4.5.3: calculator branches control axial shading paint.','// ISO 32000-1:2008 8.6.6.5/7.10.2: sampled two-input DeviceN tint endpoint painting.')
for var,data in [('Pdf',pdf),('Oracle',ob)]:
 t=re.sub(r'private const string '+var+r' = "[^"]*";',f'private const string {var} = "{base64.b64encode(data).decode()}";',t);t=re.sub(r'Decode\('+var+r', "[^"]*"\)',f'Decode({var}, "{h(data)}")',t)
(p/'DeviceNSampledTintTests.cs').write_text(t);print(json.dumps(dict(id=ID,pdf_bytes=len(pdf),pdf_sha256=h(pdf),oracle_sha256=h(ob),source_sha256=h(t.encode()),regions=len(regions),visits_72_144=[visits,4*visits],models=models),indent=2))
