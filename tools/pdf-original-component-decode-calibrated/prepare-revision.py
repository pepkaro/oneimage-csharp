# SPDX-License-Identifier: MIT
from pathlib import Path
from fractions import Fraction as F
import json,hashlib,subprocess,re,base64,sys,platform
p=Path(__file__).resolve().parent;old=p/'prior-held';h=lambda b:hashlib.sha256(b).hexdigest()
a=(old/'author.py').read_text().replace("ID='ISO-IMAGE-DECODE-MATTE-01'","ID='ISO-IMAGE-DECODE-MATTE-02'")
needle=" for i in range(2):c+=' '.join([format(output(i,0,'literal')/255,'.12f')]*3)+f' rg {208+i*32} 40 32 32 re f\\n'"
replacement=" for i in range(2):\n  flat=F(13,204) if i==0 else F(output(i,0,'literal'),255)\n  c+=' '.join([format(float(flat),'.12f')]*3)+f' rg {208+i*32} 40 32 32 re f\\n'"
assert a.count(needle)==1;a=a.replace(needle,replacement)
needle=" ob=(json.dumps(o,indent=2)+'\\n').encode();"
replacement=" o['revision_of']='ISO-IMAGE-DECODE-MATTE-01'\n o['calibration']=dict(patch='flat/background-0-cell-0',nominal_rgb8=16,fraction='13/204',code_units_fraction='65/4',pdf_literal='0.063725490196',reason='Independent interior point of common floor/nearest 16 bin; not a claim of equal continuous color to 16/255',image_regions_expected_values_and_tolerances='Unchanged')\n"+needle
assert a.count(needle)==1;a=a.replace(needle,replacement);(p/'author.py').write_text(a)
r=subprocess.run(['python',str(p/'author.py')],text=True,capture_output=True,check=True);(p/'author-preparation.json').write_text(r.stdout)
b=(old/'original.pdf').read_bytes();n=(p/'original.pdf').read_bytes();before=b'0.062745098039 0.062745098039 0.062745098039 rg 208 40 32 32 re f';after=b'0.063725490196 0.063725490196 0.063725490196 rg 208 40 32 32 re f'
assert b.count(before)==1 and len(before)==len(after) and b.replace(before,after)==n
q=F(13,204)*255;assert q==F(65,4) and q.numerator//q.denominator==16 and (q+F(1,2)).numerator//(q+F(1,2)).denominator==16
literal=F('0.063725490196')*255;assert 16<literal<F(33,2)
o=json.loads((old/'oracle.json').read_text());v=json.loads((p/'oracle.json').read_text());assert o['regions']==v['regions'] and o['model_checks']==v['model_checks']
s=(old/'ImageComponentDecodeMatteTests.cs').read_text().replace('ImageComponentDecodeMatteTests','ImageComponentDecodeMatteCalibrationTests').replace('image-decode-matte','image-decode-matte-calibrated')
for var,name in [('Pdf','original.pdf'),('Oracle','oracle.json')]:
 data=(p/name).read_bytes();s=re.sub('private const string '+var+r' = "[^"]*";',lambda m:'private const string '+var+' = "'+base64.b64encode(data).decode()+'";',s)
 s=re.sub(r'byte\[\] '+('pdf' if var=='Pdf' else 'oracleBytes')+r' = Decode\('+var+r', "[a-f0-9]+"\);','byte[] '+('pdf' if var=='Pdf' else 'oracleBytes')+' = Decode('+var+', "'+h(data)+'");',s)
assert s.isascii();(p/'ImageComponentDecodeMatteCalibrationTests.cs').write_text(s);(p/'ImageComponentDecodeMatteTests.cs').unlink()
def normalize(s):
 for cls in ['ImageComponentDecodeMatteCalibrationTests','ImageComponentDecodeMatteTests']:s=s.replace(cls,'COMMON_CLASS')
 s=s.replace('image-decode-matte-calibrated','COMMON_CAPTURE').replace('image-decode-matte','COMMON_CAPTURE')
 s=re.sub(r'private const string (Pdf|Oracle) = "[^"]*";',r'private const string \1 = "COMMON_INPUT";',s)
 s=re.sub(r'Decode\((Pdf|Oracle), "[a-f0-9]+"\)',r'Decode(\1, "COMMON_SHA")',s)
 return s
assert normalize(s)==normalize((old/'ImageComponentDecodeMatteTests.cs').read_text())
proof=dict(revision='ISO-IMAGE-DECODE-MATTE-02',prior='ISO-IMAGE-DECODE-MATTE-01',prior_archive_sha256='94a189697849cbafd1816078100a50e157722bc25293b0935c0df469ffd1e43e',prior_pdf_sha256=h(b),new_pdf_sha256=h(n),pdf_bytes=len(n),exact_pdf_difference='One rg operand triple only, at flat lower cell0; all other PDF bytes identical, including image objects and xref offsets',before=before.decode(),after=after.decode(),regions_identical=True,models_identical=True,normalized_test_assertions_identical=True,normalized_test_sha256=h(normalize(s).encode()),expected_rgb8_still=[16,16,16],tolerance_still=0,calibration_math='13/204 * 255 = 65/4 = 16.25; floor and nearest both16. The finite PDF decimal is strictly inside [16,16.5).',stage='Verified before any revision02 reference capture',prior_hold='Preserved unchanged, with its measured15/16 difference; no retroactive pass',counts='Separate original revision, not a second underlying behavior or a regrade of revision01')
(p/'revision-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
audit=json.loads((old/'source-audit.json').read_text());audit['id']='ISO-IMAGE-DECODE-MATTE-02';audit['calibration_revision']=proof;(p/'source-audit.json').write_text(json.dumps(audit,indent=2)+'\n')
rsp=p/'focused-compile.rsp';oldroot='/tmp/oneimage-component-matte-06otyb4v';text=rsp.read_text()
for name in ['product','analyzers']:text=text.replace(oldroot+'/'+name,str(p/name))
for name in ['FocusedProgram.cs','OneImage.Pdf.Tests.AssemblyInfo.g.cs','OneImage.Pdf.Tests.GlobalUsings.g.cs']:text=text.replace(oldroot+'/'+name,str(p/name))
text=text.replace(oldroot+'/ImageComponentDecodeMatteTests.cs',str(p/'ImageComponentDecodeMatteCalibrationTests.cs'));rsp.write_text(text)
f=p/'grade-product.py';f.write_text(f.read_text().replace('ImageComponentDecodeMatteTests.cs','ImageComponentDecodeMatteCalibrationTests.cs').replace('image-decode-matte','image-decode-matte-calibrated'))
r=json.loads((p/'runtime-pins.json').read_text());r['python']=sys.version;r['platform']=platform.platform()
for a in r['product']:a['path']=a['path'].replace(oldroot,str(p))
for a in r['files']+r['canvas_native_modules']:
 path=Path(a['file']);assert path.stat().st_size==a['bytes'] and h(path.read_bytes())==a['sha256']
for a in r['product']:assert h(Path(a['path']).read_bytes())==a['sha256']
for a in r['analyzers']:assert h((p/'analyzers'/a['file']).read_bytes())==a['sha256']
config=Path(oldroot)/'dotnet/sdk/10.0.403/Sdks/Microsoft.NET.Sdk/analyzers/build/config/analysislevel_10_recommended.globalconfig';assert h(config.read_bytes())==r['globalConfigSha256']
(p/'runtime-pins.json').write_text(json.dumps(r,indent=2)+'\n')
names=['original.pdf','oracle.json','author.py','manifest.json','source-audit.json','ImageComponentDecodeMatteCalibrationTests.cs','verify-captures.py','references.py','render-pdfjs.mjs','revision-proof.json','prepare-revision.py']
(p/'frozen-before-capture.json').write_text(json.dumps(dict(stage='Revision02 completely frozen before its first capture; held revision01 unchanged',files={n:dict(bytes=(p/n).stat().st_size,sha256=h((p/n).read_bytes())) for n in names}),indent=2)+'\n')
print(json.dumps(dict(pdf_bytes=len(n),pdf_sha256=h(n),oracle_sha256=h((p/'oracle.json').read_bytes()),source_sha256=h(s.encode()),proof_sha256=h((p/'revision-proof.json').read_bytes()),frozen_files=len(names),assertions_and_regions_unchanged=True),indent=2))
