# SPDX-License-Identifier: MIT
# Independently authored ASCII85 image integration and exact endpoint controls.
from pathlib import Path
import json,hashlib,base64,re
p=Path(__file__).resolve().parent;h=lambda b:hashlib.sha256(b).hexdigest();ID='ISO-ASCII85-PARTIAL-IMAGE-01';W,H=816,144
samples=bytes([0,0,0,0,255,0,255])
def encode85(data,short_zero):
 out=bytearray()
 for i in range(0,len(data),4):
  chunk=data[i:i+4];n=len(chunk);v=int.from_bytes(chunk+b'\0'*(4-n),'big');digits=bytearray(5)
  for j in range(4,-1,-1):digits[j]=v%85+33;v//=85
  if n==4 and chunk==b'\0'*4 and short_zero:out+=b'z'
  else:out+=digits[:n+1]
 return bytes(out)+b'~>'
short=encode85(samples,True);expanded=encode85(samples,False)
assert short[:-2]==base64.a85encode(samples,adobe=False) and short[:1]==b'z'
assert len(short[1:-2])==4 and short[1:-2]==expanded[5:-2]
assert base64.a85decode(short[:-2])==base64.a85decode(expanded[:-2])==samples
ops=['1 1 1 rg 0 0 816 144 re f'];regions=[]
for name,dx,image in [('subject/ascii85',16,'Short'),('control/expanded-ascii85',216,'Expanded'),('control/raw',416,'Raw'),('flat',616,None)]:
 ops.append(f'0 0 1 rg {dx-8} 40 184 48 re f')
 if image:ops.append(f'q 168 0 0 32 {dx} 48 cm /{image} Do Q')
 else:
  for i,v in enumerate(samples):ops.append(f'{int(v==255)} g {dx+24*i} 48 24 32 re f')
 for i,v in enumerate(samples):regions.append(dict(id=name+f'/sample-{i}',rect=[dx+24*i+8,56,8,16],rgb=[v]*3))
 for suffix,rect in [('left',[dx-6,52,4,24]),('right',[dx+170,52,4,24]),('top',[dx+8,82,152,4]),('bottom',[dx+8,42,152,4])]:regions.append(dict(id=name+'/'+suffix+'-blue-guard',rect=rect,rgb=[0,0,255]))
ops.append('0 g 800 128 6 6 re f')
for n,r,c in [('above',[8,104,784,6],[255]*3),('below',[8,16,784,6],[255]*3),('left-page',[0,32,4,64],[255]*3),('right-page',[800,32,4,64],[255]*3),('orientation',[801,129,4,4],[0]*3)]:regions.append(dict(id=n,rect=r,rgb=c))
content=('\n'.join(ops)+'\n').encode()
def stream(entries,data):return (f'<< {entries} /Length {len(data)} >>\nstream\n'.encode()+data+b'\nendstream')
image='/Type /XObject /Subtype /Image /Width 7 /Height 1 /ColorSpace /DeviceGray /BitsPerComponent 8 /Decode [0 1] /Interpolate false'
objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 816 144] /CropBox [0 0 816 144] /Resources << /XObject << /Short 5 0 R /Expanded 6 0 R /Raw 7 0 R >> >> /Contents 4 0 R >>',stream('',content),stream(image+' /Filter /ASCII85Decode',short),stream(image+' /Filter /ASCII85Decode',expanded),stream(image,samples)]
pdf=bytearray(b'%PDF-1.7\n% Original MIT ASCII85 image final-group integration\n');offs=[]
for i,o in enumerate(objs,1):offs.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+o+b'\nendobj\n'
x=len(pdf);pdf+=b'xref\n0 8\n0000000000 65535 f \n'
for off in offs:pdf+=f'{off:010d} 00000 n \n'.encode()
pdf+=f'trailer\n<< /Size 8 /Root 1 0 R >>\nstartxref\n{x}\n%%EOF\n'.encode();(p/'original.pdf').write_bytes(pdf)
models=[]
for name,wrong in [('replace-partial-tail-with-zero',[0,0,0,0,0,0,0]),('ignore-zero-group-and-left-align-tail',[255,0,255,0,0,0,0]),('zero-shortcut-emits-one-byte',[0,255,0,255,0,0,0])]:
 bad=sum(8*16 for a,b in zip(samples,wrong) if a!=b);assert bad>0;models.append(dict(model=name,scope='Predicted subject sample interiors; independent controls/guards unchanged; no invalid encoded streams generated',wrong_samples=wrong,wrong_pixel_visits_72_144=[bad,4*bad]))
visits=sum(r['rect'][2]*r['rect'][3] for r in regions);o=dict(id=ID,width=W,height=H,coordinate_system='PDF bottom-left x,y,width,height; exact opaque endpoint and blue interiors away from all edges',contract='A valid ASCII85 zero-group plus final four-character partial group delivers all seven image samples in order. Expanded-zero ASCII85, raw bytes and flat geometry agree. Parser-level byte rules are existing baseline coverage and receive no new credit.',decoded_samples=list(samples),short_encoding=short.decode(),expanded_encoding=expanded.decode(),encoded_lengths=[len(short),len(expanded)],decoded_sha256=h(samples),image_geometry=dict(width=7,height=1,bits_per_component=8,color_space='DeviceGray',Decode=[0,1],Interpolate=False,size_points=[168,32],translations_x=[16,216,416,616],translation_y=48),regions=regions,tolerance=0,visits_72=visits,models=models)
(p/'oracle.json').write_text(json.dumps(o,indent=2)+'\n');ob=(p/'oracle.json').read_bytes();(p/'manifest.json').write_text(json.dumps(dict(cases=[dict(id=ID,file='original.pdf',sha256=h(pdf),dpis=[72,144],license='MIT',annotations='none',user_unit=1)]),indent=2)+'\n')
t=(p/'author-template.cs.txt').read_text().replace('MeetingOpenSubpathsTests','Ascii85PartialImageTests').replace('SeparateOpenSubpathsDoNotJoinAtSharedEndpoint','Ascii85PartialGroupPreservesImageSamples').replace('464 * scale','816 * scale').replace('10384',str(visits)).replace('meeting-open-subpaths','ascii85-partial-image').replace('Trait("Section", "8.5.3.2")','Trait("Section", "7.4.3")');t=t.replace('// ISO 32000-1:2008 8.5.1/8.5.3.2: separate open subpaths do not join at coincident endpoints.','// ISO 32000-1:2008 7.4.3/8.9: valid ASCII85 final-group output reaches the image in sample order.')
for var,data in [('Pdf',pdf),('Oracle',ob)]:
 t=re.sub(r'private const string '+var+r' = "[^"]*";',f'private const string {var} = "{base64.b64encode(data).decode()}";',t);t=re.sub(r'Decode\('+var+r', "[^"]*"\)',f'Decode({var}, "{h(data)}")',t)
(p/'Ascii85PartialImageTests.cs').write_text(t);print(json.dumps(dict(id=ID,pdf_bytes=len(pdf),pdf_sha256=h(pdf),oracle_sha256=h(ob),source_sha256=h(t.encode()),regions=len(regions),visits_72_144=[visits,4*visits],ascii85=[short.decode(),expanded.decode()],models=models),indent=2))
