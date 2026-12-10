# SPDX-License-Identifier: MIT
"""Positive shrinking concentric circles with independent ascending and circle controls."""
from pathlib import Path
import json,hashlib,base64,math
P=Path(__file__).resolve().parent;H=lambda b:hashlib.sha256(b).hexdigest();J=lambda x:(json.dumps(x,indent=2)+'\n').encode()
W,HT=480,160
CYAN=[0,255,255];BLACK=[0,0,0];WHITE=[255,255,255]
def inside(x,y,r):a,b,w,h=r;return a<=x<a+w and b<=y<b+h
def pixel(x,y,mode='correct'):
 if inside(x,y,(16,144,24,8)):return BLACK
 panel=int(x//160);u=x-panel*160
 if not inside(u,y,(16,8,128,128)):return WHITE
 r=math.hypot(u-80,y-72)
 if r<16 or r>=48:return CYAN
 if panel==0 and mode=='missing':return CYAN
 if panel==0 and mode=='sorted-radii-unchanged-colors':return BLACK if r<32 else WHITE
 boundary=24 if panel==0 and mode=='wrong-band-radius' else 32
 return WHITE if r<boundary else BLACK
regions=[]
def guard(n,r):
 x,y,w,h=r;v={tuple(pixel(a+.5,b+.5)) for b in range(y,y+h) for a in range(x,x+w)};assert len(v)==1,(n,v);v=v.pop();regions.append(dict(name=n,rect=list(r),rgb=list(v)))
for panel,label in enumerate(['shrinking48to16','ascending16to48-reversed-colors','cubic-circle-control']):
 for n,r in [('hole',(74,66,12,12)),('inner-east',(100,68,8,8)),('inner-west',(52,68,8,8)),('inner-north',(76,92,8,8)),('inner-south',(76,44,8,8)),('outer-east',(116,68,8,8)),('outer-west',(36,68,8,8)),('outer-north',(76,108,8,8)),('outer-south',(76,28,8,8)),('inner-diagonal',(94,86,4,4)),('outer-diagonal',(104,96,4,4)),('outside-east',(132,68,8,8)),('outside-diagonal',(36,108,4,4)),('page-paper',(148,12,8,120))]:guard(label+'/'+n,(panel*160+r[0],r[1],r[2],r[3]))
guard('orientation-marker',(18,146,20,4));guard('marker-paper',(44,146,20,4))
visits=sum(r['rect'][2]*r['rect'][3] for r in regions);models={}
for mode in ['missing','sorted-radii-unchanged-colors','wrong-band-radius']:
 wrong=sum(pixel(x+.5,y+.5,mode)!=r['rgb'] for r in regions for y in range(r['rect'][1],r['rect'][1]+r['rect'][3]) for x in range(r['rect'][0],r['rect'][0]+r['rect'][2]));assert wrong>0;models[mode]=dict(wrong72=wrong,wrong144=wrong*4)
o=J(dict(id='ISO-RADIAL-SHRINKING-CIRCLES-01',license='MIT',width=W,height=HT,dpis=[72,144],tolerance=0,coordinates='PDF bottom-left; half-open integer guards inset from radii16,32,48; cubic circle contours excluded',regions=regions))
content='0 1 1 rg\n16 8 128 128 re f 176 8 128 128 re f 336 8 128 128 re f\nq /Domain sh Q\nq 1 0 0 1 160 0 cm /Unit sh Q\n'
def N(x):return f'{x:.12f}'.rstrip('0').rstrip('.')
def circle(cx,cy,r):
 k=4/3*math.tan(math.pi/8)*r
 return f'{N(cx+r)} {N(cy)} m\n'+''.join(' '.join(N(x) for x in row)+' c\n' for row in [(cx+r,cy+k,cx+k,cy+r,cx,cy+r),(cx-k,cy+r,cx-r,cy+k,cx-r,cy),(cx-r,cy-k,cx-k,cy-r,cx,cy-r),(cx+k,cy-r,cx+r,cy-k,cx+r,cy)])+'h f\n'
for color,r in [('0 g',48),('1 g',32),('0 1 1 rg',16)]:content+=color+'\n'+circle(400,72,r)
content+='0 g 16 144 24 8 re f\n'
def fn(domain,bound,reverse=False):return f'<< /FunctionType 3 /Domain [{domain}] /Functions [<< /FunctionType 2 /Domain [0 1] /C0 [{'1' if reverse else '0'}] /C1 [{'1' if reverse else '0'}] /N 1 >> << /FunctionType 2 /Domain [0 1] /C0 [{'0' if reverse else '1'}] /C1 [{'0' if reverse else '1'}] /N 1 >>] /Bounds [{bound}] /Encode [0 1 0 1] >>'
def shading(r0,r1,reverse=False):return f'<< /ShadingType 3 /ColorSpace /DeviceGray /Coords [80 72 {r0} 80 72 {r1}] /Domain [0 1] /Extend [false false] /Function {fn('0 1','0.5',reverse)} >>'.encode()
def stream(b):return f'<< /Length {len(b)} >>\nstream\n'.encode()+b+b'\nendstream'
objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 480 160] /CropBox [0 0 480 160] /Resources << /Shading << /Domain 5 0 R /Unit 6 0 R >> >> /Contents 4 0 R >>',stream(content.encode()),shading(48,16),shading(16,48,True)]
pdf=b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n';offsets=[]
for i,obj in enumerate(objects,1):offsets.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n'
start=len(pdf);size=len(objects)+1;pdf+=f'xref\n0 {size}\n0000000000 65535 f \n'.encode()+b''.join(f'{v:010} 00000 n \n'.encode() for v in offsets)+f'trailer\n<< /Size {size} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode()
t=(P/'author-template.cs.txt').read_text()
for a,b in {'@@PDF@@':base64.b64encode(pdf).decode(),'@@ORACLE@@':base64.b64encode(o).decode(),'@@PDF_HASH@@':H(pdf),'@@ORACLE_HASH@@':H(o),'@@VISITS@@':str(visits)}.items():t=t.replace(a,b)
assert '@@' not in t
outputs={'original.pdf':pdf,'oracle.json':o,'ShrinkingRadialShadingTests.cs':t.encode(),'manifest.json':J(dict(schema_version=1,cases=[dict(id='radial-shrinking-circles',file='original.pdf',sha256=H(pdf),page=0,dpis=[72,144],width=W,height=HT,user_unit=1,license='MIT')])),'model-proof.json':J(dict(guards=len(regions),visits72=visits,visits144=visits*4,wrong_models=models,xref_offsets=offsets,startxref=start,streams=[len(content.encode())],parameter='s=(48-radius)/32;t=s;bound.5 ->radius32;innerwhite,outerblack',radii=[16,32,48],circle_control='Independent four-cubic circle approximations; analytic radius guards exclude all contour pixels; no whole-image equality claim',new_function_or_decoder_credit=0))}
for n,b in outputs.items():
 q=P/n
 if q.exists():assert q.read_bytes()==b,n
 else:q.write_bytes(b)
print(json.dumps(dict(pdf_bytes=len(pdf),pdf_sha256=H(pdf),oracle_sha256=H(o),test_sha256=H(t.encode()),guards=len(regions),visits72=visits,wrong_models=models),indent=2))
