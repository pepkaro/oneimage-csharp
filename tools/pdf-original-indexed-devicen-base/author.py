# SPDX-License-Identifier: MIT
# Original MIT legal Indexed-over-DeviceN PDF, lookup bytes and independent geometry.
from pathlib import Path
import json,hashlib,base64,re
p=Path(__file__).resolve().parent;h=lambda b:hashlib.sha256(b).hexdigest();ID='ISO-INDEXED-DEVICEN-BASE-01';W,H=240,336
pairs=[(0,0),(255,0),(0,255),(255,255)];lookup=bytes(v for a in pairs for v in a);rgb=[(0,0,0),(255,0,0),(0,255,0),(255,255,255)];samples=bytes(v for a in rgb for v in a)
ops=['1 1 1 rg 0 0 240 336 re f'];regions=[]
for row,(name,y) in enumerate([('indexed-image',264),('indexed-path',184),('direct-devicen-control',104),('flat-control',24)]):
 ops.append(f'0 0 1 rg 8 {y-8} 208 64 re f')
 if row==0:ops.append(f'q 192 0 0 48 16 {y} cm /Im Do Q')
 for i,(tints,color) in enumerate(zip(pairs,rgb)):
  x=16+48*i
  if row==1:ops.append(f'/IN cs {i} scn {x} {y} 48 48 re f')
  elif row==2:ops.append(f'/DN cs {tints[0]//255} {tints[1]//255} scn {x} {y} 48 48 re f')
  elif row==3:ops.append(f'{color[0]//255} {color[1]//255} {color[2]//255} rg {x} {y} 48 48 re f')
  regions.append(dict(id=f'{name}/entry-{i}',rect=[x+8,y+8,32,32],rgb=list(color)))
 for lab,r in [('left',[10,y+10,3,28]),('right',[211,y+10,3,28]),('bottom',[24,y-6,176,3]),('top',[24,y+51,176,3])]:regions.append(dict(id=name+'/'+lab+'-guard',rect=r,rgb=[0,0,255]))
ops.append('0 g 228 324 6 6 re f')
extras=[('left-page',[1,4,4,328]),('right-page',[235,4,4,328]),('gap-0',[8,84,208,8]),('gap-1',[8,164,208,8]),('gap-2',[8,244,208,8]),('above',[8,324,208,8]),('below',[8,4,208,8])]
for name,r in extras:regions.append(dict(id=name,rect=r,rgb=[255]*3))
regions.append(dict(id='orientation',rect=[229,325,4,4],rgb=[0]*3));content=('\n'.join(ops)+'\n').encode()
def stream(attrs,data):return f'<< {attrs} /Length {len(data)} >>\nstream\n'.encode()+data+b'\nendstream'
objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 240 336] /CropBox [0 0 240 336] /Resources << /ColorSpace << /DN 5 0 R /IN 6 0 R >> /XObject << /Im 7 0 R >> >> /Contents 4 0 R >>',stream('',content),b'[/DeviceN [/OriginalGreenInk /OriginalRedInk] /DeviceRGB 8 0 R]',b'[/Indexed 5 0 R 3 <0000FF0000FFFFFF>]',stream('/Type /XObject /Subtype /Image /Width 4 /Height 1 /ColorSpace 6 0 R /BitsPerComponent 8 /Interpolate false /Decode [0 255]',bytes([0,1,2,3])),stream('/FunctionType 0 /Domain [0 1 0 1] /Range [0 1 0 1 0 1] /Size [2 2] /BitsPerSample 8 /Order 1 /Encode [0 1 0 1] /Decode [0 1 0 1 0 1]',samples)]
pdf=bytearray(b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n% Original MIT Indexed two-component DeviceN base\n');offs=[]
for i,o in enumerate(objs,1):offs.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+o+b'\nendobj\n'
x=len(pdf);pdf+=b'xref\n0 9\n0000000000 65535 f \n'
for off in offs:pdf+=f'{off:010d} 00000 n \n'.encode()
pdf+=f'trailer\n<< /Size 9 /Root 1 0 R >>\nstartxref\n{x}\n%%EOF\n'.encode();(p/'original.pdf').write_bytes(pdf)
models=[]
for name in ['three-byte-entry-stride-middle-indices','swap-base-tint-components','skip-DeviceN-transform','reuse-entry-zero']:
 bad=0
 for i,color in enumerate(rgb):
  if name=='three-byte-entry-stride-middle-indices':actual={1:(0,0,0),2:(255,255,255)}.get(i,color)
  elif name=='swap-base-tint-components':actual=rgb[{0:0,1:2,2:1,3:3}[i]]
  elif name=='skip-DeviceN-transform':actual=(*pairs[i],0)
  else:actual=rgb[0]
  if actual!=color:bad+=2*32*32
 assert bad>0;models.append(dict(model=name,scope='Indexed image/path entry interiors only; direct-base/flat/guard controls unchanged',wrong_pixel_visits_72_144=[bad,4*bad]))
visits=sum(r['rect'][2]*r['rect'][3] for r in regions);o=dict(id=ID,width=W,height=H,coordinate_system='PDF bottom-left x,y,width,height; exact endpoint colors and blue guards inset >=2pt from boundaries',lookup_bytes_hex=lookup.hex(),lookup_entries_tints=[list(x) for x in pairs],base_components=2,alternate_components=3,lookup_length=8,hival=3,image_indices=[0,1,2,3],regions=regions,tolerance=0,visits_72=visits,models=models,contract='Indexed lookup decodes two base-space tint components per entry, then DeviceN converts to RGB, for both image and path paint. All indices valid; no clamp or storage-format claim.')
(p/'oracle.json').write_text(json.dumps(o,indent=2)+'\n');ob=(p/'oracle.json').read_bytes();(p/'manifest.json').write_text(json.dumps(dict(cases=[dict(id=ID,file='original.pdf',sha256=h(pdf),dpis=[72,144],license='MIT',annotations='none',user_unit=1)]),indent=2)+'\n')
t=(p/'author-template.cs.txt').read_text().replace('DeviceNSampledTintTests','IndexedDeviceNBaseTests').replace('SampledDeviceNTintsMatchFlatEndpointControls','IndexedEntriesUseDeviceNBaseComponents').replace('304 * scale','240 * scale').replace('176 * scale','336 * scale').replace('18576',str(visits)).replace('devicen-sampled-tints','indexed-devicen-base').replace('Trait("Section", "8.6.6.5")','Trait("Section", "8.6.6.3")');t=t.replace('// ISO 32000-1:2008 8.6.6.5/7.10.2: sampled two-input DeviceN tint endpoint painting.','// ISO 32000-1:2008 8.6.6.3: Indexed entries contain base-space DeviceN tint components.')
for var,data in [('Pdf',pdf),('Oracle',ob)]:
 t=re.sub(r'private const string '+var+r' = "[^"]*";',f'private const string {var} = "{base64.b64encode(data).decode()}";',t);t=re.sub(r'Decode\('+var+r', "[^"]*"\)',f'Decode({var}, "{h(data)}")',t)
(p/'IndexedDeviceNBaseTests.cs').write_text(t);print(json.dumps(dict(id=ID,pdf_bytes=len(pdf),pdf_sha256=h(pdf),oracle_sha256=h(ob),source_sha256=h(t.encode()),regions=len(regions),visits_72_144=[visits,4*visits],models=models),indent=2))
