// SPDX-License-Identifier: MIT
import fs from "node:fs";
import path from "node:path";
import {pathToFileURL} from "node:url";
import {createRequire} from "node:module";
const [runtimeRoot,input,output,dpiText,annotations]=process.argv.slice(2);
if(!['on','off'].includes(annotations))throw Error('Explicit annotation setting required');
const require=createRequire(path.join(runtimeRoot,"package.json"));
const canvas=require("@napi-rs/canvas");
globalThis.DOMMatrix=canvas.DOMMatrix;globalThis.ImageData=canvas.ImageData;globalThis.Path2D=canvas.Path2D;
const pdfjs=await import(pathToFileURL(path.join(runtimeRoot,"legacy/build/pdf.mjs")));
if(pdfjs.version!=="6.5.438"||pdfjs.build!=="0a4153349"||require("@napi-rs/canvas/package.json").version!=="1.1.1"||process.version!=="v24.22.3")throw Error('Reference pin mismatch');
const load=pdfjs.getDocument({data:new Uint8Array(fs.readFileSync(input)),isEvalSupported:false,useSystemFonts:false,enableXfa:false,useWorkerFetch:false,standardFontDataUrl:path.join(runtimeRoot,"standard_fonts")+path.sep,cMapUrl:path.join(runtimeRoot,"cmaps")+path.sep,cMapPacked:true,wasmUrl:path.join(runtimeRoot,"wasm")+path.sep});
const doc=await load.promise;if(doc.numPages!==1)throw Error("Page count changed");
const page=await doc.getPage(1);const viewport=page.getViewport({scale:Number(dpiText)/72});const target=canvas.createCanvas(Math.ceil(viewport.width),Math.ceil(viewport.height));
await page.render({canvas:target,viewport,background:"rgb(255,255,255)",annotationMode:annotations==='on'?pdfjs.AnnotationMode.ENABLE:pdfjs.AnnotationMode.DISABLE}).promise;
fs.writeFileSync(output,target.toBuffer("image/png"));
console.log(JSON.stringify({engine:"PDF.js",version:pdfjs.version,build:pdfjs.build,canvas:"1.1.1",node:process.version,backend:"Node Canvas static explicit appearances; not browser DOM",width:target.width,height:target.height,dpi:Number(dpiText),page:0,annotations,annotationMode:annotations==='on'?'ENABLE':'DISABLE',background:"white",systemFonts:false,xfa:false,eval:false,useWorkerFetch:false}));
page.cleanup();await load.destroy();
