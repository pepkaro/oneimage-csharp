# SPDX-License-Identifier: MIT
# Original MIT page-only ExtGState update sequence and independent endpoint oracle.
from pathlib import Path
import json,hashlib,base64,re
p=Path(__file__).resolve().parent;h=lambda b:hashlib.sha256(b).hexdigest();ID='ISO-GSTATE-BM-DEFAULT-VS-ABSENT-01';W,H=416,112
cells=[('subject/missing-BM','/Screen gs /Opaque gs',255),('subject/explicit-Normal','/Screen gs /Reset gs',0),('control/Screen','/Screen gs',255),('control/Normal','/Reset gs',0),('flat/white','',255),('flat/black','',0)]
ops=['1 1 1 rg 0 0 416 112 re f'];regions=[]
for i,(name,gs,color) in enumerate(cells):
 x=16+64*i;paint='1 1 1 rg' if name=='flat/white' else '0 0 0 rg';ops.append(f'q {gs} {paint} {x} 32 40 48 re f Q');regions.append(dict(id=name+'/interior',rect=[x+8,40,24,32],rgb=[color]*3))
 for n,r in [('left',[x-6,44,3,24]),('right',[x+43,44,3,24]),('bottom',[x+10,26,20,3]),('top',[x+10,83,20,3])]:regions.append(dict(id=name+'/'+n+'-guard',rect=r,rgb=[255]*3))
ops.append('0 0 0 rg 404 100 6 6 re f')
for n,r,c in [('above',[8,90,392,6],255),('below',[8,10,392,6],255),('left-page',[1,20,4,72],255),('right-page',[411,20,4,72],255),('orientation',[405,101,4,4],0)]:regions.append(dict(id=n,rect=r,rgb=[c]*3))
content=('\n'.join(ops)+'\n').encode();objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 416 112] /CropBox [0 0 416 112] /Resources << /ExtGState << /Screen << /BM /Screen >> /Opaque << /ca 1 >> /Reset << /BM /Normal >> >> >> /Contents 4 0 R >>',f'<< /Length {len(content)} >>\nstream\n'.encode()+content+b'\nendstream']
pdf=bytearray(b'%PDF-1.7\n% Original MIT explicit default BM versus absent BM\n');offs=[]
for i,o in enumerate(objs,1):offs.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+o+b'\nendobj\n'
x=len(pdf);pdf+=b'xref\n0 5\n0000000000 65535 f \n'
for off in offs:pdf+=f'{off:010d} 00000 n \n'.encode()
pdf+=f'trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n{x}\n%%EOF\n'.encode();(p/'original.pdf').write_bytes(pdf)
models=[]
for name,changed in [('missing-BM-resets-Normal',{0:0}),('explicit-Normal-treated-absent',{1:255}),('all-BM-updates-ignored',{0:0,2:0})]:
 bad=sum(24*32 for i,c in changed.items() if c!=cells[i][2]);assert bad>0;models.append(dict(model=name,scope='mode-dependent cell interiors; all flat/guard controls unchanged',wrong_pixel_visits_72_144=[bad,4*bad]))
visits=sum(r['rect'][2]*r['rect'][3] for r in regions);o=dict(id=ID,width=W,height=H,coordinate_system='PDF bottom-left x,y,width,height; opaque exact black/white interiors and guards away from boundaries',cells=[dict(id=n,gs_sequence=gs,expected_gray=c) for n,gs,c in cells],math=dict(Screen_black_on_white=255,Normal_black_on_white=0,constant_alpha=1),regions=regions,tolerance=0,visits_72=visits,models=models,contract='BM absent in a gs update preserves active Screen; BM Normal explicitly resets it. Page-only cumulative parameter update, not fresh-state mode formula or sparse-alpha credit.')
(p/'oracle.json').write_text(json.dumps(o,indent=2)+'\n');ob=(p/'oracle.json').read_bytes();(p/'manifest.json').write_text(json.dumps(dict(cases=[dict(id=ID,file='original.pdf',sha256=h(pdf),dpis=[72,144],license='MIT',annotations='none',user_unit=1)]),indent=2)+'\n')
t=(p/'author-template.cs.txt').read_text().replace('IndexedDeviceNBaseTests','BlendModeDefaultResetTests').replace('IndexedEntriesUseDeviceNBaseComponents','AbsentBlendModePreservesScreenButExplicitNormalResetsIt').replace('240 * scale','416 * scale').replace('336 * scale','112 * scale').replace('32240',str(visits)).replace('indexed-devicen-base','blend-default-reset').replace('Trait("Section", "8.6.6.3")','Trait("Section", "8.4.5")');t=t.replace('// ISO 32000-1:2008 8.6.6.3: Indexed entries contain base-space DeviceN tint components.','// ISO 32000-1:2008 8.4.5: omitted BM preserves state; explicit Normal resets active Screen.')
for var,data in [('Pdf',pdf),('Oracle',ob)]:
 t=re.sub(r'private const string '+var+r' = "[^"]*";',f'private const string {var} = "{base64.b64encode(data).decode()}";',t);t=re.sub(r'Decode\('+var+r', "[^"]*"\)',f'Decode({var}, "{h(data)}")',t)
(p/'BlendModeDefaultResetTests.cs').write_text(t);print(json.dumps(dict(id=ID,pdf_bytes=len(pdf),pdf_sha256=h(pdf),oracle_sha256=h(ob),source_sha256=h(t.encode()),regions=len(regions),visits_72_144=[visits,4*visits],models=models),indent=2))
