# SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib,json,subprocess,os
import pypdfium2 as pdfium
import pymupdf
from PIL import Image
ROOT=Path(__file__).resolve().parent
assert str(pdfium.PDFIUM_INFO)=="153.0.7999.0" and str(pdfium.PYPDFIUM_INFO)=="5.13.0"
assert pymupdf.version[:2]==("1.26.6","1.26.11")
PDFJS_ROOT=Path(os.environ["PDFJS_ROOT"]).resolve()
assert (PDFJS_ROOT/"legacy/build/pdf.mjs").is_file()
case=json.loads((ROOT/"manifest.json").read_text())["cases"][0]
src=ROOT/case["file"];assert hashlib.sha256(src.read_bytes()).hexdigest()==case["sha256"]
records=[];out=ROOT/"references"
for dpi in [72,144]:
 scale=dpi/72
 for engine in ["pdfium","mupdf","pdfjs"]:
  target=out/(case["id"]+"-"+str(dpi)+"-"+engine+".png")
  retained=(dpi==72 and engine in ["pdfium","mupdf"])
  if retained:
   assert target.is_file()
   size=Image.open(target).size
   meta=dict(engine="PDFium" if engine=="pdfium" else "MuPDF",version=str(pdfium.PDFIUM_INFO) if engine=="pdfium" else pymupdf.version[1],binding=str(pdfium.PYPDFIUM_INFO) if engine=="pdfium" else pymupdf.version[0],width=size[0],height=size[1],rotation="page-declared")
  elif engine=="pdfium":
   with pdfium.PdfDocument(src) as doc:
    assert len(doc)==1
    pg=doc[0];bmp=pg.render(scale=scale,draw_annots=False,fill_color=(255,255,255,255));image=bmp.to_pil().convert("RGB");image.save(target);size=image.size;bmp.close();pg.close()
   meta=dict(engine="PDFium",version=str(pdfium.PDFIUM_INFO),binding=str(pdfium.PYPDFIUM_INFO),width=size[0],height=size[1],rotation="page-declared")
  elif engine=="mupdf":
   with pymupdf.open(src) as doc:
    assert len(doc)==1
    pg=doc[0];pix=pg.get_pixmap(matrix=pymupdf.Matrix(scale,scale),alpha=False,annots=False);pix.save(target)
   meta=dict(engine="MuPDF",version=pymupdf.version[1],binding=pymupdf.version[0],width=pix.width,height=pix.height,rotation="page-declared")
  else:
   result=subprocess.run(["node",str(ROOT/"render-pdfjs.mjs"),str(PDFJS_ROOT),str(src),str(target),str(dpi)],text=True,capture_output=True)
   (out/(target.stem+".stderr")).write_text(result.stderr)
   if result.returncode:raise RuntimeError(result.stderr)
   meta=json.loads(result.stdout.splitlines()[-1])
  records.append(dict(id=case["id"],engine=engine,dpi=dpi,page=0,settings=dict(background="white",annotations="off",intent="display",page_box="CropBox falling back to MediaBox",physical_scale="dpi/72 with declared page transform"),input_sha256=case["sha256"],output=str(target.relative_to(ROOT)),sha256=hashlib.sha256(target.read_bytes()).hexdigest(),metadata=meta,acquisition="retained initial successful partial native capture" if retained else "new final-view capture"))
(ROOT/"reference-renders.json").write_text(json.dumps(dict(render_count=len(records),records=records,initial_attempt="Two native72DPI captures retained; PDF.js did not start because PDFJS_ROOT pointed one directory too high. Correct installed distribution root used; no frozen input or adapter edits and no duplicate native render."),indent=2)+"\n")
print(json.dumps(dict(reference_views=len(records),native_partial_reused=2,newly_completed_views=4)))
