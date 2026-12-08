# SPDX-License-Identifier: MIT
# Original legal open-subpath topology and independently enumerated rectangle controls.
from pathlib import Path
import json,hashlib,base64,re
p=Path(__file__).resolve().parent;h=lambda b:hashlib.sha256(b).hexdigest();ID='ISO-PATH-MEETING-SUBPATHS-01';W,H=464,144
cells=[('subject/separate',0,False),('control/connected',112,True),('flat/separate',224,False),('flat/connected',336,True)]
ops=['1 1 1 rg 0 0 464 144 re f'];regions=[]
for name,dx,connected in cells:
 ops.append(f'q 1 0 0 1 {dx} 0 cm 0 G 0 g 16 w 0 J 0 j 10 M')
 if name=='subject/separate':ops.append('16 48 m 64 48 l 64 48 m 64 96 l S')
 elif name=='control/connected':ops.append('16 48 m 64 48 l 64 96 l S')
 else:ops.append(('16 40 56 16 re f' if connected else '16 40 48 16 re f')+' 56 48 16 48 re f')
 ops.append('Q')
 for suffix,rect,c in [('horizontal-body',[24,44,24,8],0),('vertical-body',[60,64,8,24],0),('overlap-body',[58,50,4,4],0),('left-butt-guard',[8,44,4,8],255),('top-butt-guard',[60,100,8,4],255),('shared-corner',[66,42,4,4],0 if connected else 255),('below-guard',[24,32,24,4],255),('right-guard',[76,64,4,24],255),('inside-angle-guard',[40,72,8,8],255)]:
  rect[0]+=dx;regions.append(dict(id=name+'/'+suffix,rect=rect,rgb=[c]*3))
ops.append('0 0 0 rg 444 128 6 6 re f')
for n,r,c in [('above',[8,112,424,8],255),('below',[8,12,424,8],255),('left-page',[2,24,4,80],255),('right-page',[436,24,4,80],255),('orientation',[445,129,4,4],0)]:regions.append(dict(id=n,rect=r,rgb=[c]*3))
content=('\n'.join(ops)+'\n').encode();objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 464 144] /CropBox [0 0 464 144] /Resources << >> /Contents 4 0 R >>',f'<< /Length {len(content)} >>\nstream\n'.encode()+content+b'\nendstream']
pdf=bytearray(b'%PDF-1.7\n% Original MIT separately capped meeting subpaths\n');offs=[]
for i,o in enumerate(objs,1):offs.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+o+b'\nendobj\n'
x=len(pdf);pdf+=b'xref\n0 5\n0000000000 65535 f \n'
for off in offs:pdf+=f'{off:010d} 00000 n \n'.encode()
pdf+=f'trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n{x}\n%%EOF\n'.encode();(p/'original.pdf').write_bytes(pdf)
models=[]
for name,changed in [('merge-coincident-subpaths',{'subject/separate/shared-corner':0}),('lose-first-subpath',{'subject/separate/horizontal-body':255}),('lose-last-subpath',{'subject/separate/vertical-body':255}),('ignore-connected-join',{'control/connected/shared-corner':255})]:
 bad=sum(r['rect'][2]*r['rect'][3] for r in regions if r['id'] in changed and changed[r['id']]!=r['rgb'][0]);assert bad>0;models.append(dict(model=name,scope='Enumerated interior predictions; unchanged controls and guards otherwise',changed_region_values=changed,wrong_pixel_visits_72_144=[bad,4*bad]))
visits=sum(r['rect'][2]*r['rect'][3] for r in regions);o=dict(id=ID,width=W,height=H,coordinate_system='PDF bottom-left x,y,width,height; exact opaque black/white interiors away from all boundaries',contract='Separate open subpaths meeting at an identical coordinate retain butt caps and do not form a miter join. A connected path forms that join. Final S paints both subpaths.',analytic_geometry=dict(line_width=16,line_cap=0,line_join=0,miter_limit=10,separate_rectangles=[[16,40,48,16],[56,48,16,48]],connected_rectangles=[[16,40,56,16],[56,48,16,48]],discriminating_southeast_square=[64,40,8,8],target_corner_probe=[66,42,4,4],cell_translations=[0,112,224,336],all_state_operators_before_path=True),regions=regions,tolerance=0,visits_72=visits,models=models)
(p/'oracle.json').write_text(json.dumps(o,indent=2)+'\n');ob=(p/'oracle.json').read_bytes();(p/'manifest.json').write_text(json.dumps(dict(cases=[dict(id=ID,file='original.pdf',sha256=h(pdf),dpis=[72,144],license='MIT',annotations='none',user_unit=1)]),indent=2)+'\n')
t=(p/'author-template.cs.txt').read_text().replace('BlendModeDefaultResetTests','MeetingOpenSubpathsTests').replace('AbsentBlendModePreservesScreenButExplicitNormalResetsIt','SeparateOpenSubpathsDoNotJoinAtSharedEndpoint').replace('416 * scale','464 * scale').replace('112 * scale','144 * scale').replace('11488',str(visits)).replace('blend-default-reset','meeting-open-subpaths').replace('Trait("Section", "8.4.5")','Trait("Section", "8.5.3.2")');t=t.replace('// ISO 32000-1:2008 8.4.5: omitted BM preserves state; explicit Normal resets active Screen.','// ISO 32000-1:2008 8.5.1/8.5.3.2: separate open subpaths do not join at coincident endpoints.')
for var,data in [('Pdf',pdf),('Oracle',ob)]:
 t=re.sub(r'private const string '+var+r' = "[^"]*";',f'private const string {var} = "{base64.b64encode(data).decode()}";',t);t=re.sub(r'Decode\('+var+r', "[^"]*"\)',f'Decode({var}, "{h(data)}")',t)
(p/'MeetingOpenSubpathsTests.cs').write_text(t);print(json.dumps(dict(id=ID,pdf_bytes=len(pdf),pdf_sha256=h(pdf),oracle_sha256=h(ob),source_sha256=h(t.encode()),regions=len(regions),visits_72_144=[visits,4*visits],models=models),indent=2))
