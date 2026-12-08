# SPDX-License-Identifier: MIT
# Original ordinary page Contents current-path continuity; no external assets.
from pathlib import Path
import json,hashlib,base64,re
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
labels=['split-path','unsplit-control','flat-control']
probes=[('horizontal-core',[32,28,40,8],0),('vertical-core',[84,48,8,48],0),('connected-outer-corner',[90,26,4,4],0),('inner-paper',[72,44,4,8],255),('above',[80,112,16,4],255),('below',[24,12,72,4],255),('left',[12,24,4,80],255),('right',[104,24,4,80],255),('diagonal-paper',[48,64,16,16],255),('before-butt-start',[16,28,4,8],255),('beyond-butt-end',[84,108,8,4],255)]
regions=[]
for panel,label in enumerate(labels):
 for name,r,v in probes:regions.append(dict(id=label+'/'+name,rect=[panel*128+r[0],*r[1:]],rgb=[v]*3))
for name,r in [('bottom-left',[4,4,8,4]),('bottom-right',[372,4,8,4]),('top-left',[4,124,8,4]),('top-right',[348,124,8,4])]:regions.append(dict(id='page/'+name,rect=r,rgb=[255]*3))
regions.append(dict(id='page/orientation',rect=[376,128,4,4],rgb=[0]*3))
pieces=['1 g 0 0 384 136 re f\n0 G 16 w 0 J 0 j 10 M [] 0 d\n24 32 m 88 32 l\n','88 104 l\n','S\n','0 G 16 w 0 J 0 j 10 M [] 0 d\n152 32 m 216 32 l 216 104 l S\n','0 g 280 24 72 16 re f 336 40 16 64 re f\n0 g 376 128 4 4 re f\n']
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 384 136] /CropBox [0 0 384 136] /Resources << >> /Contents [4 0 R 5 0 R 6 0 R 7 0 R 8 0 R] >>']+[f'<< /Length {len(s)} >>\nstream\n{s}\nendstream' for s in pieces]
pdf='%PDF-1.7\n% Original MIT current path across page Contents; ASCII-only file\n';offsets=[]
for i,obj in enumerate(objects,1):offsets.append(len(pdf));pdf+=f'{i} 0 obj\n{obj}\nendobj\n'
xref=len(pdf);pdf+='xref\n0 9\n0000000000 65535 f \n'+''.join(f'{x:010d} 00000 n \n' for x in offsets)+f'trailer\n<< /Size 9 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'
pb=pdf.encode('ascii')
for i,x in enumerate(offsets,1):assert pb[x:].startswith(f'{i} 0 obj\n'.encode())
assert pb[xref:].startswith(b'xref\n')
for m in re.finditer(rb'<< /Length (\d+) >>\nstream\n(.*?)\nendstream',pb,re.S):assert int(m[1])==len(m[2])
oracle=dict(id='ISO-CONTENTS-PATH-CONTINUITY-01',license='MIT',width=384,height=136,coordinate_system='PDF points, bottom-left',tolerance=0,regions=regions,scope="One current path and current point continue across legal token-boundary page Contents streams until S in the third stream. Unsplit concatenation, miter/butt geometry, basic line painting and flat rectangles are existing controls, not newly credited.")
ob=(json.dumps(oracle,indent=2)+'\n').encode('ascii')
s=(P/'author-template.cs.txt').read_text().replace('VerticalCharacterSpacingTests','ContentsArrayPathContinuityTests').replace('SignedVerticalCharacterSpacingMatchesLiteralPositions','PendingPathAndCurrentPointCrossContentStreamBoundaries').replace('vertical-character-spacing','contents-path-continuity').replace('9.3.2/9.4.4: signed vertical Tc at normal horizontal scale.','7.7.3.3/Table30 and8.5.2.1: current path spans Contents stream boundaries.').replace('[Trait("Section", "9.3.2")]','[Trait("Section", "7.7.3.3")]').replace('1008 * scale','384 * scale').replace('176 * scale','136 * scale').replace('int expectedVisits = 36240;','int expectedVisits = 6336;')
for name,b in [('Pdf',pb),('Oracle',ob)]:
 s=re.sub(r'(private const string '+name+r' = ")[^"]*(";)',lambda m:m[1]+base64.b64encode(b).decode()+m[2],s)
 s=re.sub(r'(Decode\('+name+r', ")[^"]*("\))',lambda m:m[1]+H(b)+m[2],s)
assert H(pb)=='e80e969fb7c1137e1b938a7db083332730cc0754b52db9a13cbd8ba53bd487a7'
assert H(ob)=='cd1969e474f899f74d1988423aed20f913145667776f7f0f28108c8ebec5d7d6'
assert H(s.encode())=='60f43a9f27c16a10571a0d3b700c9204f50e4a72d0b2281929595cd3ec2b2a74'
for n,b in [('original.pdf',pb),('oracle.json',ob),('ContentsArrayPathContinuityTests.cs',s.encode())]:(P/n).write_bytes(b)
print(json.dumps(dict(status='Exact generator replay only; not compilation or rendering',pdf_sha256=H(pb),oracle_sha256=H(ob),source_sha256=H(s.encode()),regions=len(regions),objects=len(objects),stream_lengths=list(map(len,pieces)),offsets=offsets,startxref=xref)))
