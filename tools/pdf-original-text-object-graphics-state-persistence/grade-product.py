# SPDX-License-Identifier: MIT
from pathlib import Path
import json,hashlib,re,base64
from PIL import Image
p=Path(__file__).resolve().parent
h=lambda b:hashlib.sha256(b).hexdigest()
freeze=json.loads((p/'frozen-before-capture.json').read_text())
for n,v in freeze['files'].items():assert h((p/n).read_bytes())==v['sha256'],n
assert json.loads((p/'reference-grading.json').read_text())['agreement']
log=[json.loads(l) for l in (p/'focused-execution.log').read_text().splitlines() if l.startswith('{')]
loaded=[r for r in log if r.get('kind')=='loaded-runtime-pin'];assert len(loaded)==4
old=json.loads((p/'runtime-pins.json').read_text());expected={r['name']:r['sha256'] for r in old['product']}
for r in loaded:assert r['sha256']==expected[r['name']] and h(Path(r['path']).read_bytes())==r['sha256']
starts=[r for r in log if r.get('$type')=='test-starting'];passed=[r for r in log if r.get('$type')=='test-passed'];assert len(starts)==len(passed)==2 and len({r['TestCaseUniqueID'] for r in passed})==2
assert not any(r.get('$type') in ['test-failed','error'] for r in log)
discovery=json.loads((p/'discovery.log').read_text().splitlines()[-1]);assert len(discovery)==2 and {r['ID'] for r in discovery}=={r['TestCaseUniqueID'] for r in passed}
compile_log=(p/'focused-compile.log').read_text();assert not re.search(r'\b(?:warning|error)\s+[A-Z]+\d+',compile_log,re.I)
source=(p/'TextObjectGraphicsStatePersistenceTests.cs').read_text()
for var,n in [('Pdf','original.pdf'),('Oracle','oracle.json')]:
 b=base64.b64decode(re.search('private const string '+var+r' = "([^"]*)"',source)[1],validate=True);assert b==(p/n).read_bytes()
o=json.loads((p/'oracle.json').read_text());rows=[]
for dpi in [72,144]:
 s=dpi//72;f=p/'product-captures'/f'text-object-graphics-state-persistence-{dpi}.rgba';b=f.read_bytes();meta=json.loads(f.with_suffix('.json').read_text());assert h(b)==meta['sha256']
 w,hh=meta['width'],meta['height'];assert (w,hh)==(o['width']*s,o['height']*s) and len(b)==w*hh*4
 im=Image.frombytes('RGBA',(w,hh),b);png=f.with_suffix('.png');im.save(png)
 wrong=visits=0
 for r in o['regions']:
  x,y,rw,rh=r['rect'];pixels=im.crop((x*s,(o['height']-y-rh)*s,(x+rw)*s,(o['height']-y)*s))
  wrong+=sum(v!=tuple(r['rgb']+[255]) for v in pixels.getdata());visits+=rw*rh*s*s
 assert wrong==0
 rows.append(dict(dpi=dpi,width=w,height=hh,visits=visits,wrong=wrong,rgba_sha256=h(b),png_sha256=h(png.read_bytes())))
old['product']=loaded
for f in old['files']:
 assert Path(f['file']).stat().st_size==f['bytes'] and h(Path(f['file']).read_bytes())==f['sha256']
for a in old['analyzers']:assert h((p/'analyzers'/a['file']).read_bytes())==a['sha256']
(p/'runtime-pins.json').write_text(json.dumps(old,indent=2)+'\n')
out=dict(unique_rows=2,total_executions=2,passed=2,failed=0,analyzers=5,compiler_diagnostics=0,source_sha256=h(source.encode()),source_embedded_bytes_verified=True,loaded=loaded,rows=rows,normal_project_build='Not run; existing full-project CI hold unchanged. Focused compilation only.',coverage='One independently authored ISO-TEXT-OBJECT-GRAPHICS-STATE-01 rendering assertion. Two DPI rows; no current OnePDF semantic or upstream parity claim; existing holds unchanged.')
(p/'product-grading.json').write_text(json.dumps(out,indent=2)+'\n')
(p/'execution-accounting.json').write_text(json.dumps(dict(original_pdfs=1,selected_expected_images=2,reference_captures=6,qualifying_reference_captures=6,ungraded_reference_captures=0,unique_product_rows=2,actual_product_executions=2,compile_invocations=1,failed_process_creation_attempts=0,analyzers=5,diagnostics=0,full_ci='pending/not rerun',existing_holds='unchanged'),indent=2)+'\n')
print(json.dumps(out,indent=2))
