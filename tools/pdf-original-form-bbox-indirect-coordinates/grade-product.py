# SPDX-License-Identifier: MIT
from pathlib import Path
import json,hashlib,re,base64
from PIL import Image
p=Path(__file__).resolve().parent
h=lambda b:hashlib.sha256(b).hexdigest()
for name,meta in json.loads((p/'frozen-before-capture.json').read_text())['files'].items():assert h((p/name).read_bytes())==meta['sha256'],name
assert json.loads((p/'reference-grading.json').read_text())['agreement']
records=[json.loads(l) for l in (p/'focused-execution.log').read_text().splitlines() if l.startswith('{')]
loaded=[r for r in records if r.get('kind')=='loaded-runtime-pin'];pins=json.loads((p/'runtime-pins.json').read_text());expect={r['name']:r['sha256'] for r in pins['product']};assert len(loaded)==4
for r in loaded:assert r['sha256']==expect[r['name']] and h(Path(r['path']).read_bytes())==r['sha256']
started=[r for r in records if r.get('$type')=='test-starting'];passed=[r for r in records if r.get('$type')=='test-passed'];assert len(started)==len(passed)==2 and len({r['TestCaseUniqueID'] for r in passed})==2
assert not any(r.get('$type') in ['test-failed','error'] for r in records)
discovery=json.loads((p/'discovery.log').read_text().splitlines()[-1]);assert len(discovery)==2 and {r['ID'] for r in discovery}=={r['TestCaseUniqueID'] for r in passed}
assert not re.search(r'\b(?:warning|error)\s+[A-Z]+\d+',(p/'focused-compile.log').read_text(),re.I)
source=(p/'FormBBoxIndirectCoordinatesTests.cs').read_text()
for var,name in [('Pdf','original.pdf'),('Oracle','oracle.json')]:assert base64.b64decode(re.search('private const string '+var+r' = "([^"]*)"',source)[1],validate=True)==(p/name).read_bytes()
o=json.loads((p/'oracle.json').read_text());rows=[]
for dpi in [72,144]:
 s=dpi//72;f=p/'product-captures'/f'form-bbox-indirect-coordinates-{dpi}.rgba';b=f.read_bytes();m=json.loads(f.with_suffix('.json').read_text());assert h(b)==m['sha256'];w,hh=m['width'],m['height'];assert (w,hh)==(o['width']*s,o['height']*s) and len(b)==w*hh*4
 im=Image.frombytes('RGBA',(w,hh),b);im.save(f.with_suffix('.png'));wrong=visits=0
 for r in o['regions']:
  x,y,rw,rh=r['rect'];part=im.crop((x*s,(o['height']-y-rh)*s,(x+rw)*s,(o['height']-y)*s));wrong+=sum(v!=tuple(r['rgb']+[255]) for v in part.getdata());visits+=rw*rh*s*s
 assert wrong==0
 rows.append(dict(dpi=dpi,width=w,height=hh,visits=visits,wrong=wrong,rgba_sha256=h(b),png_sha256=h(f.with_suffix('.png').read_bytes())))
for x in pins['files']:assert Path(x['file']).stat().st_size==x['bytes'] and h(Path(x['file']).read_bytes())==x['sha256']
for x in pins['analyzers']:assert h((p/'analyzers'/x['file']).read_bytes())==x['sha256']
pins['product']=loaded;(p/'runtime-pins.json').write_text(json.dumps(pins,indent=2)+'\n')
out=dict(id=o['id'],unique_rows=2,total_executions=2,passed=2,failed=0,analyzers=5,compiler_diagnostics=0,source_sha256=h(source.encode()),source_embedded_bytes_verified=True,loaded=loaded,rows=rows,test_case_ids=[r['TestCaseUniqueID'] for r in passed],normal_project_build='Not run; focused compilation only; existing full CI hold unchanged.',scope='Only numeric elements of a Form BBox are the proposed new assertion; prior page-box/Matrix/whole-array indirection, direct bounds, restoration and flat controls receive no duplicate credit.')
(p/'product-grading.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
