# SPDX-License-Identifier: MIT
from pathlib import Path
import json,hashlib,shutil,subprocess,os,re
P=Path(__file__).resolve().parent;rt=P/'runtime';sdk=rt/'dotnet';prod=P/'product';src=P/'source';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pins=json.loads((P/'required-pins.json').read_text());inputs=json.loads((P/'rebuilt-source-inputs.json').read_text());assert inputs['pin']=='eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12' and len(inputs['files'])==307
for f in inputs['files']:assert H(src/f['path'])==f['sha256']
refdir=next((sdk/'packs/Microsoft.NETCore.App.Ref').glob('*/ref/net10.0'));refs=sorted(refdir.glob('*.dll'));csc=sdk/'sdk/10.0.403/Roslyn/bincore/csc.dll';dn=sdk/'dotnet'
an=P/'analyzers';an.mkdir(exist_ok=True)
wanted=['Microsoft.CodeAnalysis.CSharp.NetAnalyzers.dll','Microsoft.CodeAnalysis.NetAnalyzers.dll','System.Text.Json.SourceGeneration.dll','System.Text.RegularExpressions.Generator.dll','xunit.analyzers.dll']
expected=['8237bee387127c2666b4eee7841f0501f3f7543855fb2eab36ce65952316c774','584d6dd702c0cd6cb224a534a35d1b75514d25297e22e54f077c12cd692a7611','b43a11e2c5c5a8f09d53430387089c84a37442431ebbec5a63e381ce05ee7c27','fd3e72f57400296a842685b28f40b700a86b5fd98dde56b4a6cb2e351b3f3858','866342de0fb9304d29a168912a5eba2682e572276b5248b694fdf04a4388c0b1']
for n,h in zip(wanted,expected):
 found=list((rt/'packages' if n=='xunit.analyzers.dll' else sdk).rglob(n));assert len(found)==1 and H(found[0])==h;shutil.copyfile(found[0],an/n)
config=next(sdk.rglob('analysislevel_10_recommended.globalconfig'));assert H(config)=='e12982fbdfe40ca25d782f67e9d9b094d9fa1b89ab83e0ad1b4b116a0783643a';shutil.copyfile(config,an/'analysislevel.globalconfig')
defines='TRACE,NET,NET10_0,NETCOREAPP,NETCOREAPP3_1_OR_GREATER,'+','.join('NET'+str(i)+'_0_OR_GREATER' for i in range(5,11))
globalusings='global using System;\nglobal using System.Collections.Generic;\nglobal using System.IO;\nglobal using System.Linq;\nglobal using System.Threading;\nglobal using System.Threading.Tasks;\n';(P/'Product.GlobalUsings.g.cs').write_text(globalusings)
def attrs(name,friends):
 return 'using System.Reflection;\n[assembly: AssemblyVersion("1.11.1.0")]\n[assembly: AssemblyFileVersion("1.11.1.0")]\n[assembly: AssemblyInformationalVersion("1.11.1+eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12")]\n[assembly: System.Runtime.Versioning.TargetFramework(".NETCoreApp,Version=v10.0",FrameworkDisplayName=".NET 10.0")]\n'+''.join('[assembly: System.Runtime.CompilerServices.InternalsVisibleTo("'+f+'")]\n' for f in friends)
def compile(name,args,log):
 rsp=P/(log+'.rsp');rsp.write_text('\n'.join(args)+'\n');r=subprocess.run([str(dn),str(csc),'@'+str(rsp)],cwd=prod,capture_output=True);(P/(log+'.stdout')).write_bytes(r.stdout);(P/(log+'.stderr')).write_bytes(r.stderr);print(log,r.returncode,flush=True);assert r.returncode==0,(r.stdout[-6000:],r.stderr[-2000:]);return r
common=['/nologo','/target:library','/langversion:latest','/nullable:enable','/deterministic+','/optimize+','/debug:portable','/unsafe+','/define:'+defines,'/pathmap:'+str(src)+'=/_/source']+['/reference:'+str(r) for r in refs]+['/analyzer:'+str(an/n) for n in wanted[2:4]]
for name,folder,friends,extra in [
 ('OneImage','OneImage',['OneImage.'+n for n in ['Tests','Benchmarks','AotSmoke','Svg','Metafile','Tools','JpegHash','Fuzz','Text','Psd','Pdf']],['/resource:'+str(src/'src/OneImage/Color/Data/generic-cmyk.bin')+',generic-cmyk.bin']),
 ('OneImage.Pdf','OneImage.Pdf',['OneImage.Pdf.Tests','OneImage.Fuzz'],['/reference:'+str(prod/'OneImage.dll'),'/reference:'+str(prod/'OnePdf.dll'),'/reference:'+str(prod/'OnePdf.Fonts.dll')])]:
 meta=P/(name+'.AssemblyInfo.g.cs');meta.write_text(attrs(name,friends));cs=sorted((src/'src'/folder).rglob('*.cs'));compile(name,common+['/out:'+str(prod/(name+'.dll')),'/pdb:'+name+'.pdb',str(P/'Product.GlobalUsings.g.cs'),str(meta)]+extra+[str(q) for q in cs],'rebuild-'+name)
identities=[dict(name=n,sha256=H(prod/(n+'.dll')),source_pin='eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12' if n.startswith('OneImage') else '7dfb0e36ef830358c9d854328564e4e7cdd4a924') for n in ['OneImage','OneImage.Pdf','OnePdf','OnePdf.Fonts']]
receipt=dict(mode='Focused Roslyn source rebuild, not a normal project/MSBuild build',source_pin=inputs['pin'],all307_source_blob_hashes_verified=True,source_files=inputs['file_count'],rebuilt_product_hashes=identities,full_project_CI=False)
(P/'source-rebuild-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
assets=json.loads((rt/'focused-restore/obj/project.assets.json').read_text());target=assets['targets']['net10.0'];cr=[];runtime=[]
for key,v in target.items():
 folder=rt/'packages'/assets['libraries'][key]['path']
 for n in v.get('compile',{}):
  if n.endswith('.dll'):cr.append(folder/n)
 for n in v.get('runtime',{}):
  if n.endswith('.dll'):runtime.append(folder/n)
for q in runtime:shutil.copyfile(q,prod/q.name)
(P/'Test.GlobalUsings.g.cs').write_text(globalusings+'global using Xunit;\n');(P/'Test.AssemblyInfo.g.cs').write_text(attrs('OneImage.Pdf.Tests',[]))
args=['/nologo','/target:exe','/langversion:latest','/nullable:enable','/deterministic+','/optimize+','/debug:portable','/warnaserror+','/nowarn:1701,1702','/define:'+defines,'/out:'+str(prod/'OneImage.Pdf.Tests.dll'),'/pdb:OneImage.Pdf.Tests.pdb','/analyzerconfig:'+str(an/'analysislevel.globalconfig')]+['/reference:'+str(q) for q in refs+cr+[prod/(n+'.dll') for n in ['OneImage','OneImage.Pdf','OnePdf','OnePdf.Fonts']]]+['/analyzer:'+str(an/n) for n in wanted]+[str(P/n) for n in ['Test.GlobalUsings.g.cs','Test.AssemblyInfo.g.cs','FocusedProgram.cs','CcittGroupThreeByteAlignRasterTests.cs']]
r=compile('OneImage.Pdf.Tests',args,'focused-compile');assert not r.stderr and not re.search(rb'warning|error',r.stdout,re.I)
(P/'compile-receipt.json').write_text(json.dumps(dict(standalone_focused=True,source_sha256=H(P/'CcittGroupThreeByteAlignRasterTests.cs'),analyzers=5,warnings_as_errors=True,diagnostics=0,product_mode='Source-rebuilt exact commit; new recorded DLL hashes',full_project_CI=False),indent=2)+'\n')
(prod/'OneImage.Pdf.Tests.runtimeconfig.json').write_text(json.dumps(dict(runtimeOptions=dict(tfm='net10.0',framework=dict(name='Microsoft.NETCore.App',version='10.0.14'),configProperties={'System.Globalization.Invariant':True})),indent=2)+'\n')
env=os.environ.copy();env.update(DOTNET_CLI_HOME=str(rt/'cli-home'),DOTNET_CLI_TELEMETRY_OPTOUT='1',ORIGINAL_PDF_CASE_CAPTURE_DIR=str(P/'product-captures'))
r=subprocess.run([str(dn),str(prod/'OneImage.Pdf.Tests.dll'),'-noLogo','-noColor'],cwd=prod,env=env,capture_output=True);(P/'focused-tests.stdout').write_bytes(r.stdout);(P/'focused-tests.stderr').write_bytes(r.stderr);print('focused-tests',r.returncode,flush=True);print(r.stdout.decode()[-1400:],flush=True);assert r.returncode==0,(r.stdout[-2000:],r.stderr[-2000:])
text=r.stdout.decode();assert re.search(r'Total:\s*2,.*Errors:\s*0,.*Failed:\s*0,.*Skipped:\s*0',text)
loaded=[json.loads(l) for l in text.splitlines() if l.startswith('{"kind":"loaded-runtime-pin"')];assert len(loaded)==4
for x,e in zip(loaded,identities):assert x['name']==e['name'] and x['sha256']==e['sha256'];x.pop('path')
(P/'focused-accounting.json').write_text(json.dumps(dict(unique_rows=2,passed=2,failed=0,skipped=0,dpis=[72,144],loaded_runtime_pins=loaded,product_mode='Controlled source compilation at eb47d5a; measured DLL identities apply to this cohort',normal_CI='Unverified'),indent=2)+'\n')
r=subprocess.run(['python',str(P/'verify-product-captures.py')],cwd=P,capture_output=True);(P/'product-verify.stdout').write_bytes(r.stdout);(P/'product-verify.stderr').write_bytes(r.stderr);assert r.returncode==0,(r.stdout,r.stderr);print(r.stdout.decode(),flush=True)
