# SPDX-License-Identifier: MIT
"""Original ordinary nonidentity CIDToGIDMap painting; own MIT geometric font only."""
from pathlib import Path
from io import BytesIO
import json,base64,hashlib
from fontTools.ttLib import TTFont
P=Path(__file__).resolve().parent;H=lambda b:hashlib.sha256(b).hexdigest();J=lambda x:(json.dumps(x,indent=2)+'\n').encode()
font=(P/'original-font.ttf').read_bytes();assert len(font)==840 and H(font)=='3b84fed754260e6ff2febebca17848ca39adc2840675cef8525e3a7f7b0ee3eb'
f=TTFont(BytesIO(font));assert f.getGlyphOrder()==['.notdef','upright','wide'] and f['head'].unitsPerEm==1000
assert f['hmtx']['upright'][0]==600 and f['hmtx']['wide'][0]==800
for n,box in [('upright',(0,0,200,300)),('wide',(0,0,300,150))]:
 g=f['glyf'][n];assert (g.xMin,g.yMin,g.xMax,g.yMax)==box
W,HT=624,112
# Independently enumerated page geometry: CID1 selects GID2 width800, CID2 selects GID1 width600.
shapes=[(20,32,30,15),(100,32,20,30),(160,32,30,15)]
def inside(x,y,r):a,b,w,h=r;return a<=x<a+w and b<=y<b+h
def pixel(x,y,mode='correct'):
 if inside(x,y,(16,88,24,8)):return 0
 panel=int(x//208);u=x-panel*208
 if not 0<=panel<3:return 255
 ss=shapes
 if panel==0:
  if mode=='missing':return 255
  if mode=='identity-map':ss=[(20,32,20,30),(100,32,30,15),(160,32,20,30)]
  if mode=='gid-as-cid-width':ss=[(20,32,30,15),(80,32,20,30),(160,32,30,15)]
 return 0 if any(inside(u,y,s) for s in ss) else 255
regions=[]
def guard(n,r):
 x,y,w,h=r;v={pixel(xx+.5,yy+.5) for yy in range(y,y+h) for xx in range(x,x+w)};assert len(v)==1,(n,v);c=v.pop();regions.append(dict(name=n,rect=list(r),rgb=[c]*3))
for panel,label in enumerate(['mapped-font','identity-font-control','flat-control']):
 for i,(x,y,w,h) in enumerate(shapes):
  guard(f'{label}/g{i}/ink',(panel*208+x+2,y+2,w-4,h-4))
  for side,r in [('left',(x-6,y+2,4,h-4)),('right',(x+w+2,y+2,4,h-4)),('above',(x+2,y+h+2,w-4,4)),('below',(x+2,y-6,w-4,4))]:guard(f'{label}/g{i}/{side}',(r[0]+panel*208,r[1],r[2],r[3]))
 guard(label+'/advance-gap',(panel*208+76,34,20,20));guard(label+'/paper-top',(panel*208+48,80,140,16))
guard('orientation-marker',(18,90,20,4));guard('marker-paper',(44,90,20,4))
visits=sum(r['rect'][2]*r['rect'][3] for r in regions);models={}
for mode in ['missing','identity-map','gid-as-cid-width']:
 wrong=sum(sum(pixel(x+.5,y+.5,mode)!=r['rgb'][0] for y in range(r['rect'][1],r['rect'][1]+r['rect'][3]) for x in range(r['rect'][0],r['rect'][0]+r['rect'][2])) for r in regions);assert wrong>0;models[mode]=dict(wrong72=wrong,wrong144=wrong*4)
o=J(dict(id='ISO-CIDTOGID-RASTER-01',license='MIT',width=W,height=HT,dpis=[72,144],tolerance=0,coordinates='PDF bottom-left; half-open integer guards; contours excluded',regions=regions))
content='0 g BT /FM 100 Tf 1 0 0 1 20 32 Tm <000100020001> Tj ET\nBT /FI 100 Tf 1 0 0 1 228 32 Tm <000200010002> Tj ET\n'
for x,y,w,h in shapes:content+=f'{x+416} {y} {w} {h} re f\n'
content+='16 88 24 8 re f\n'
def stream(b,e=''):return f'<< {e} /Length {len(b)} >>\nstream\n'.encode()+b+b'\nendstream'
def type0(cid):return f'<< /Type /Font /Subtype /Type0 /BaseFont /OriginalVerticalCID /Encoding /Identity-H /DescendantFonts [{cid} 0 R] >>'.encode()
def cid(widths,map):return f'<< /Type /Font /Subtype /CIDFontType2 /BaseFont /OriginalVerticalCID /CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> /FontDescriptor 9 0 R /DW 600 /W [1 [{widths}]] /CIDToGIDMap {map} >>'.encode()
mapbytes=bytes.fromhex('000000020001')
objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 624 112] /CropBox [0 0 624 112] /Resources << /Font << /FM 5 0 R /FI 7 0 R >> >> /Contents 4 0 R >>',stream(content.encode()),type0(6),cid('800 600','11 0 R'),type0(8),cid('600 800','/Identity'),b'<< /Type /FontDescriptor /FontName /OriginalVerticalCID /Flags 4 /FontBBox [0 0 300 300] /ItalicAngle 0 /Ascent 800 /Descent -200 /CapHeight 700 /StemV 80 /FontFile2 10 0 R >>',stream(font,f'/Length1 {len(font)}'),stream(mapbytes)]
pdf=b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n';offset=[]
for i,b in enumerate(objs,1):offset.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+b+b'\nendobj\n'
start=len(pdf);pdf+=b'xref\n0 12\n0000000000 65535 f \n'+b''.join(f'{v:010} 00000 n \n'.encode() for v in offset)+f'trailer\n<< /Size 12 /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode()
t=(P/'author-template.cs.txt').read_text()
for a,b in {'@@PDF@@':base64.b64encode(pdf).decode(),'@@ORACLE@@':base64.b64encode(o).decode(),'@@PDF_HASH@@':H(pdf),'@@ORACLE_HASH@@':H(o),'@@VISITS@@':str(visits)}.items():t=t.replace(a,b)
assert '@@' not in t
outputs={'original.pdf':pdf,'oracle.json':o,'CidToGidRasterTests.cs':t.encode(),'manifest.json':J(dict(schema_version=1,cases=[dict(id='cidtogid-map-raster',file='original.pdf',sha256=H(pdf),page=0,dpis=[72,144],width=W,height=HT,user_unit=1,license='MIT')])),'model-proof.json':J(dict(guards=len(regions),visits72=visits,visits144=visits*4,wrong_models=models,xref_offsets=offset,startxref=start,streams=[len(content.encode()),840,6],map_hex=mapbytes.hex(),literal_page_shapes=shapes,font_size=100,source_CID_widths=[800,600],control_CID_widths=[600,800],new_font_design_credit=0,parser_mapping_credit=0))}
for n,b in outputs.items():
 q=P/n
 if q.exists():assert q.read_bytes()==b,n
 else:q.write_bytes(b)
print(json.dumps(dict(pdf_bytes=len(pdf),pdf_sha256=H(pdf),test_sha256=H(t.encode()),oracle_sha256=H(o),guards=len(regions),visits72=visits,wrong_models=models),indent=2))
