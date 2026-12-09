#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Prepared adapter; no execution claimed.
from pathlib import Path
import hashlib,json,subprocess,os
import pypdfium2 as pdfium
import pymupdf
ROOT=Path(__file__).resolve().parent
assert str(pdfium.PDFIUM_INFO)=="153.0.7999.0" and str(pdfium.PYPDFIUM_INFO)=="5.13.0"
assert pymupdf.version[:2]==("1.26.6","1.26.11")
PDFJS_ROOT=Path(os.environ["PDFJS_ROOT"]).resolve()
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 c=json.loads((ROOT/"manifest.json").read_text());src=ROOT/c["file"]
 assert hashfile(src)==c["sha256"];records=[]
 out=ROOT/"references";out.mkdir(exist_ok=True)
 for dpi in c["dpis"]:
  scale=dpi/72
  # Each engine opens once per DPI; both pages are rendered before closing.
  for engine in ["pdfium","mupdf","pdfjs"]:
   if engine=="pdfjs":
    run=subprocess.run(["node",str(ROOT/"render-pdfjs.mjs"),str(PDFJS_ROOT),str(src),str(out),str(dpi)],capture_output=True,text=True,check=True)
    (out/("pdfjs-"+str(dpi)+".stderr")).write_text(run.stderr)
    for meta in json.loads(run.stdout.splitlines()[-1])["pages"]:
     target=out/meta["output"]
     records.append(dict(id=c["slug"],engine=engine,dpi=dpi,page=meta["page"],input_sha256=c["sha256"],output=str(target.relative_to(ROOT)),sha256=hashfile(target),same_document=True,page_order=[0,1],metadata=meta))
    continue
   doc=pdfium.PdfDocument(src) if engine=="pdfium" else pymupdf.open(src)
   with doc:
    assert len(doc)==2
    for page in [0,1]:
     target=out/(c["slug"]+"-"+str(dpi)+"-"+engine+"-p"+str(page)+".png")
     pg=doc[page]
     if engine=="pdfium":
      bmp=pg.render(scale=scale,draw_annots=False,fill_color=(255,255,255,255))
      image=bmp.to_pil().convert("RGB");image.save(target);width,height=image.size;bmp.close();pg.close()
      meta=dict(version=str(pdfium.PDFIUM_INFO),binding=str(pdfium.PYPDFIUM_INFO))
     else:
      pix=pg.get_pixmap(matrix=pymupdf.Matrix(scale,scale),alpha=False,annots=False);pix.save(target);width,height=pix.width,pix.height
      meta=dict(version=pymupdf.version[1],binding=pymupdf.version[0])
     records.append(dict(id=c["slug"],engine=engine,dpi=dpi,page=page,input_sha256=c["sha256"],output=str(target.relative_to(ROOT)),sha256=hashfile(target),same_document=True,page_order=[0,1],metadata=dict(**meta,width=width,height=height)))
 for r in records:r["settings"]=dict(background="opaque white",annotations="off",intent="display",page_box="explicit CropBox equals MediaBox",scale="dpi/72",rotation=0)
 (ROOT/"reference-renders.json").write_text(json.dumps(dict(render_count=len(records),records=records),indent=2)+"\n")
 print(json.dumps(dict(captures=len(records),sessions=6,unique_inputs=1)))
if __name__=="__main__":main()
