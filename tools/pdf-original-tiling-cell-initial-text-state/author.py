# SPDX-License-Identifier: MIT
"""Original bounded conforming PDF with independently specified flat guards."""
from pathlib import Path
import json,hashlib,base64
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:(json.dumps(x,indent=2)+'\n').encode()
BLACK=[0,0,0];WHITE=[255,255,255]
def inside(x,y,r):
 a,b,w,h=r
 return a<=x<a+w and b<=y<b+h
def stream(meta,b):
 if isinstance(b,str):b=b.encode()
 return ('<< '+meta+' /Length '+str(len(b))+' >>\nstream\n').encode()+b+b'\nendstream'
def build(objects):
 pdf=b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n';offsets=[]
 for i,obj in enumerate(objects,1):
  offsets.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n'
 start=len(pdf);size=len(objects)+1
 pdf+=f'xref\n0 {size}\n0000000000 65535 f \n'.encode()+b''.join(f'{v:010} 00000 n \n'.encode() for v in offsets)+f'trailer\n<< /Size {size} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode()
 return pdf,offsets,start


ID='ISO-TILING-CELL-INITIAL-TEXT-STATE-01';SLUG='tiling-cell-initial-text-state';TEST='TilingCellInitialTextStateTests.cs';W,HT=576,208
from io import BytesIO
from fontTools.ttLib import TTFont
font=(P/'original-font.ttf').read_bytes()
assert len(font)==1108 and H(font)=='1fcf278bb38b522a6229777903ddf91bda36dc28e2d59cc401171fdb5aeea824'
f=TTFont(BytesIO(font),checkChecksums=2);assert f['head'].unitsPerEm==1000 and f['OS/2'].fsType==0
assert f.getBestCmap()[65]=='positive' and f['hmtx']['positive']==(1000,200)
assert list(f['glyf']['positive'].coordinates)==[(200,0),(200,600),(600,600),(600,0)]
YELLOW=[255,255,0];SETTINGS=[(6,.5),(10,1.5)]
def shape(x,y,tc,tz):
 for a in range(2):
  if inside(x,y,(4+a*(20+tc)*tz+4*tz,4,8*tz,12)):return True
 return False
def pixel(x,y,mode='correct'):
 if inside(x,y,(560,196,8,6)):return BLACK
 for row,base in enumerate([24,120]):
  for panel,origin in enumerate([16,208,400]):
   if inside(x,y,(origin,base,128,64)):
    xx=(x-16)%64;yy=(y-24)%32;tc,tz=0,1
    if panel==0:
     if mode=='inherit-both':tc,tz=SETTINGS[row]
     elif mode=='inherit-Tc':tc=SETTINGS[row][0]
     elif mode=='inherit-Tz':tz=SETTINGS[row][1]
     elif mode=='skip-paint':return YELLOW
    return BLACK if shape(xx,yy,tc,tz) else YELLOW
 return WHITE
models=['inherit-both','inherit-Tc','inherit-Tz','skip-paint']
def makeguards():
 for row,base in enumerate([24,120]):
  for panel,(label,origin) in enumerate(zip(['implicit-defaults','explicit-defaults','flat-control'],[16,208,400])):
   for cy in range(2):
    for cx in range(2):
     a=origin+64*cx;b=base+32*cy
     for n,r in [('first-ink',(a+10,b+6,4,8)),('second-ink',(a+30,b+6,4,8)),('left-gap',(a+2,b+6,2,8)),('between',(a+18,b+6,8,8)),('right-gap',(a+38,b+6,10,8)),('above',(a+8,b+20,32,8))]:
      guard(f'{label}/row{row}/cell{cx}-{cy}/{n}',r)
   guard(f'{label}/row{row}/paper-left',(origin-8,base+8,4,48))
 guard('orientation',(562,198,4,2));guard('marker-paper',(540,198,8,2))
cell='0 g\nBT /F 20 Tf 1 0 0 1 4 4 Tm (AA) Tj ET\n'
explicit='0 g\nBT /F 20 Tf 0 Tc 100 Tz 1 0 0 1 4 4 Tm (AA) Tj ET\n'
content=''
for row,(tc,tz) in enumerate(SETTINGS):
 base=[24,120][row];content+=f'{tc} Tc {int(tz*100)} Tz\n'
 for panel,origin in enumerate([16,208,400]):
  content+=f'1 1 0 rg {origin} {base} 128 64 re f\n'
  if panel<2:content+=f'/Pattern cs /P{panel} scn {origin} {base} 128 64 re f\n'
  else:
   content+='0 g\n'
   for cy in range(2):
    for cx in range(2):
     for gx in [8,28]:content+=f'{origin+cx*64+gx} {base+cy*32+4} 8 12 re f\n'
content+='0 g 560 196 8 6 re f\n'
pat='/Type /Pattern /PatternType 1 /PaintType 1 /TilingType 1 /BBox [0 0 64 32] /XStep 64 /YStep 32 /Matrix [1 0 0 1 16 24] /Resources << /Font << /F 7 0 R >> >>'
objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 576 208] /CropBox [0 0 576 208] /Resources << /Pattern << /P0 5 0 R /P1 6 0 R >> >> /Contents 4 0 R >>',stream('',content),stream(pat,cell),stream(pat,explicit),b'<< /Type /Font /Subtype /TrueType /BaseFont /OriginalBearingRects /FirstChar 65 /LastChar 65 /Widths [1000] /Encoding /WinAnsiEncoding /FontDescriptor 8 0 R >>',b'<< /Type /FontDescriptor /FontName /OriginalBearingRects /Flags 32 /FontBBox [-200 0 600 600] /ItalicAngle 0 /Ascent 800 /Descent 0 /CapHeight 600 /StemV 80 /FontFile2 9 0 R >>',stream('/Length1 '+str(len(font)),font)]
stream_lengths=[len(content.encode()),len(cell.encode()),len(explicit.encode()),len(font)]

regions=[]
def guard(name,r):
 x,y,w,h=r;values={tuple(pixel(a+.5,b+.5)) for b in range(y,y+h) for a in range(x,x+w)}
 assert len(values)==1,(name,values)
 assert {tuple(pixel((a+.5)/2,(b+.5)/2)) for b in range(y*2,(y+h)*2) for a in range(x*2,(x+w)*2)}==values,(name,'144DPIguard')
 regions.append(dict(name=name,rect=list(r),rgb=list(values.pop())))
makeguards()
visits=sum(v['rect'][2]*v['rect'][3] for v in regions);proof={}
for mode in models:
 wrong=sum(pixel(x+.5,y+.5,mode)!=r['rgb'] for r in regions for y in range(r['rect'][1],r['rect'][1]+r['rect'][3]) for x in range(r['rect'][0],r['rect'][0]+r['rect'][2]))
 assert wrong>0,mode
 proof[mode]=dict(wrong72=wrong,wrong144=wrong*4)
oracle=J(dict(id=ID,license='MIT',width=W,height=HT,dpis=[72,144],tolerance=0,coordinates='PDF bottom-left; half-open integer guards inset from all edges',regions=regions))
pdf,offsets,start=build(objects)
t=(P/'author-template.cs.txt').read_text()
for a,b in {'@@PDF@@':base64.b64encode(pdf).decode(),'@@ORACLE@@':base64.b64encode(oracle).decode(),'@@PDF_HASH@@':H(pdf),'@@ORACLE_HASH@@':H(oracle),'@@VISITS@@':str(visits)}.items():t=t.replace(a,b)
assert '@@' not in t
outputs={'original.pdf':pdf,'oracle.json':oracle,TEST:t.encode(),'manifest.json':J(dict(schema_version=1,cases=[dict(id=SLUG,file='original.pdf',sha256=H(pdf),page=0,dpis=[72,144],width=W,height=HT,user_unit=1,license='MIT')])),'model-proof.json':J(dict(guards=len(regions),visits72=visits,visits144=visits*4,wrong_models=proof,xref_offsets=offsets,startxref=start,streams=stream_lengths,ordinary_conforming=True,new_decoder_credit=0))}
for n,b in outputs.items():
 q=P/n
 if q.exists():assert q.read_bytes()==b,n
 else:q.write_bytes(b)
print(json.dumps(dict(pdf_bytes=len(pdf),pdf_sha256=H(pdf),oracle_sha256=H(oracle),test_sha256=H(t.encode()),guards=len(regions),visits72=visits,wrong_models=proof),indent=2))
