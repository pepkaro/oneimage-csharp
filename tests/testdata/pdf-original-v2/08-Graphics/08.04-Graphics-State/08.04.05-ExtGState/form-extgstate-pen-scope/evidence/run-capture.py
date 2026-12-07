# SPDX-License-Identifier: MIT
"""Pin verification and provenance around unchanged saved reference adapters."""
import pathlib,json,hashlib,sys,subprocess,os,runpy,platform,shutil
import pypdfium2,pypdfium2_raw,pymupdf
ROOT=pathlib.Path(__file__).resolve().parent
PDFJS=pathlib.Path("/tmp/oneimage-form-reference-wunjdqp6/node/node_modules/pdfjs-dist")
sha=lambda p:hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
assert str(pypdfium2.PDFIUM_INFO)=="153.0.7999.0" and str(pypdfium2.PYPDFIUM_INFO)=="5.13.0"
assert pymupdf.mupdf_version=="1.26.11" and pymupdf.__version__=="1.26.6"
native={"pdfium":pathlib.Path(pypdfium2_raw.__file__).parent/"libpdfium.so","mupdf":pathlib.Path(pymupdf.__file__).parent/"libmupdf.so.26.11"}
expected={"pdfium":"224f8ece41f7e35891f11c10073b7b7062d7a18e9ef870586162a85c46130f7d","mupdf":"2802c2bfedc5b2f4381d93dc2367c9987fa307fabc45c7a041d819c950cc5791"}
for engine,p in native.items():assert sha(p)==expected[engine]
assert sha(PDFJS/"legacy/build/pdf.mjs")=="2792b7c390ad6d5f4245d326b70deebbc990fa4bcac691412f6df886abb9e867"
canvas=PDFJS.parent/"@napi-rs/canvas";assert json.loads((canvas/"package.json").read_text())["version"]=="1.1.1"
assert subprocess.check_output(["node","--version"],text=True).strip()=="v24.22.3"
manifest=json.loads((ROOT/"manifest.json").read_text())
for case in manifest["cases"]:
 assert sha(ROOT/case["file"])==case["sha256"]
 with pymupdf.open(ROOT/case["file"]) as doc:
  assert len(doc)==1 and doc[0].rotation==0 and list(doc[0].cropbox)==[0,0,case["width"],case["height"]]
preflight={"python":sys.version,"platform":platform.platform(),"node":"v24.22.3","PDFJS_ROOT":str(PDFJS),"versions":manifest["render_contract"]["engines"],"runtimeArtifacts":[]}
paths=list(native.values())+[pathlib.Path(pymupdf.__file__).parent/"libmupdfcpp.so.26.11",PDFJS/"legacy/build/pdf.mjs",PDFJS/"legacy/build/pdf.worker.mjs",canvas/"index.js",PDFJS.parent/"@napi-rs/canvas-linux-x64-gnu/skia.linux-x64-gnu.node",PDFJS.parent.parent/"package-lock.json",pathlib.Path(shutil.which("node"))]
for p in paths:preflight["runtimeArtifacts"].append({"path":str(p),"bytes":p.stat().st_size,"sha256":sha(p)})
(ROOT/"runtime-preflight.json").write_text(json.dumps(preflight,indent=2)+"\n")
os.environ["PDFJS_ROOT"]=str(PDFJS)
runpy.run_path(str(ROOT/"references.py"),run_name="__main__")
loaded=sorted({line.split()[-1] for line in pathlib.Path("/proc/self/maps").read_text().splitlines() if "libpdfium.so" in line or "libmupdf" in line})
(ROOT/"loaded-native-libraries.json").write_text(json.dumps([{"path":p,"sha256":sha(p)} for p in loaded],indent=2)+"\n")
