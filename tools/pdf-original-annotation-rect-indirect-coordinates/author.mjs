// SPDX-License-Identifier: MIT
import fs from "node:fs";
import path from "node:path";
import {fileURLToPath} from "node:url";
import {createHash} from "node:crypto";
const root=path.dirname(fileURLToPath(import.meta.url));
const build=function build(hash,b64,template) {
 const id="ISO-ANNOT-RECT-INDIRECT-COORDINATES-01",slug="annotation-rect-indirect-coordinates";
 const stream=(dict,s)=>"<< "+dict+" /Length "+s.length+" >>\nstream\n"+s+"\nendstream";
 const content="q\n0 0 1 rg 188 24 56 40 re f\n1 0 0 rg 188 24 14 10 re f\n0 g 252 8 8 8 re f\nQ\n";
 const ap="q\n0 0 1 rg -4 6 28 20 re f\n1 0 0 rg -4 6 7 5 re f\nQ\n";
 const objects=[
 "<< /Type /Catalog /Pages 2 0 R >>",
 "<< /Type /Pages /Count 1 /Kids [3 0 R] >>",
 "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 268 104] /CropBox [0 0 268 104] /Rotate 0 /Resources << >> /Contents 4 0 R /Annots [7 0 R 6 0 R] >>",
 stream("",content),
 stream("/Type /XObject /Subtype /Form /FormType 1 /BBox [-4 6 24 26] /Matrix [1 0 0 1 0 0] /Resources << >>",ap),
 "<< /Type /Annot /Subtype /Stamp /P 3 0 R /Rect [104 24 160 64] /F 4 /Border [0 0 0] /AP << /N 5 0 R >> >>",
 "<< /Type /Annot /Subtype /Stamp /P 3 0 R /Rect [8 0 R 9 0 R 10 0 R 11 0 R] /F 4 /Border [0 0 0] /AP << /N 5 0 R >> >>",
 "20","24","76","64"
 ];
 let pdf="%PDF-1.7\n",offsets=[];
 for(let i=0;i<objects.length;i++){offsets.push(pdf.length);pdf+=(i+1)+" 0 obj\n"+objects[i]+"\nendobj\n";}
 const xref=pdf.length;
 pdf+="xref\n0 12\n0000000000 65535 f \n";
 for(const off of offsets)pdf+=String(off).padStart(10,"0")+" 00000 n \n";
 pdf+="trailer\n<< /Size 12 /Root 1 0 R >>\nstartxref\n"+xref+"\n%%EOF\n";
 const regions=[],correct=[];
 function region(name,rect,rgb){regions.push({name,rect,rgb});}
 for(const [name,x] of [["indirect",20],["direct",104],["flat",188]]) {
  correct.push({rect:[x,24,56,40],rgb:[0,0,255]},{rect:[x,24,14,10],rgb:[255,0,0]});
  region(name+"-blue-main",[x+18,30,32,28],[0,0,255]);
  region(name+"-blue-upper-left",[x+3,38,8,20],[0,0,255]);
  region(name+"-red-marker",[x+3,27,8,4],[255,0,0]);
  region(name+"-left-white",[x-8,30,4,28],[255,255,255]);
  region(name+"-right-white",[x+60,30,4,28],[255,255,255]);
  region(name+"-below-white",[x+4,16,48,4],[255,255,255]);
  region(name+"-above-white",[x+4,68,48,4],[255,255,255]);
 }
 correct.push({rect:[252,8,8,8],rgb:[0,0,0]});
 region("orientation-marker",[254,10,4,4],[0,0,0]);
 region("upper-paper",[8,88,252,4],[255,255,255]);
 const visits=regions.reduce((a,p)=>a+p.rect[2]*p.rect[3],0);
 const oracle={schema:1,id,width:268,height:104,coordinates:"PDF x right/y up, integer rectangles, opaque exact RGB interiors",regions,visits_72:visits,visits_144:visits*4,primary:"12.5.2/Table164",secondary:["7.3.10","7.9.5","12.5.5"],scope:"Individual numeric Rect references resolve before normal static appearance placement; no parser-unit, new fitting rule or whole-array indirection credit"};
 const model=(x,y,shapes)=>{let v=[255,255,255];for(const p of shapes){const [a,b,w,h]=p.rect;if(x>=a&&x<a+w&&y>=b&&y<b+h)v=p.rgb;}return v;};
 function score(shapes,scale){let wrong=0,visits=0;for(const p of regions){const [x,y,w,h]=p.rect;for(let j=y*scale;j<(y+h)*scale;j++)for(let i=x*scale;i<(x+w)*scale;i++){visits++;if(model((i+.5)/scale,(j+.5)/scale,shapes).some((v,k)=>v!==p.rgb[k]))wrong++;}}return{visits,wrong};}
 const variants={literal:correct,"omit-indirect-annotation":correct.slice(2),"object-numbers-as-coordinates":[{rect:[8,9,2,2],rgb:[0,0,255]},...correct.slice(2)],"transpose-rect-coordinate-axes":[{rect:[24,20,40,56],rgb:[0,0,255]},{rect:[24,20,10,14],rgb:[255,0,0]},...correct.slice(2)]};
 const results={};for(const scale of [1,2]){results[72*scale]={};for(const [k,v]of Object.entries(variants))results[72*scale][k]=score(v,scale);if(results[72*scale].literal.wrong!==0)throw Error("independent flat model failure");}
 for(const v of Object.values(results))for(const [k,x]of Object.entries(v))if(k!=="literal"&&x.wrong===0)throw Error("wrong model equivalent");
 for(let i=0;i<objects.length;i++)if(!pdf.slice(offsets[i]).startsWith((i+1)+" 0 obj\n"))throw Error("xref");
 if(!pdf.slice(xref).startsWith("xref\n"))throw Error("startxref");
 for(const o of objects)if(o.includes("\nstream\n")){const [head,rest]=o.split("\nstream\n");const body=rest.slice(0,rest.lastIndexOf("\nendstream"));if(Number(/\/Length (\d+)/.exec(head)[1])!==body.length)throw Error("stream length");}
 const oracleText=JSON.stringify(oracle,null,2)+"\n";
 let cs=template;for(const [k,v]of Object.entries({"@@PDF@@":b64(pdf),"@@ORACLE@@":b64(oracleText),"@@PDF_HASH@@":hash(pdf),"@@ORACLE_HASH@@":hash(oracleText),"@@VISITS@@":String(visits)}))cs=cs.split(k).join(v);
 if(cs.includes("@@"))throw Error("unfilled template");
 const proof={id,scope:oracle.scope,constructed_from:"Independent MIT literal objects, numeric values and geometry; no upstream input",page:[268,104],rect:[20,24,76,64],references:[8,9,10,11],numeric_objects:[20,24,76,64],direct_control:[104,24,160,64],flat_control:[188,24,244,64],appearance_bbox:[-4,6,24,26],appearance_matrix:[1,0,0,1,0,0],fitting_scale:[2,2],red_marker_size:[14,10],object_offsets:offsets,startxref:xref,objects:11,streams:2,regions:regions.length,model_comparisons:results,checks:"Hosted pure-JavaScript syntax and analytic flat-model checks only; no PDF parser, compiler, engine or product execution."};
 return {"original.pdf":pdf,"oracle.json":oracleText,"AnnotationRectIndirectCoordinatesTests.cs":cs,"model-proof.json":JSON.stringify(proof,null,2)+"\n","manifest.json":JSON.stringify({schema:1,cases:[{id:slug,file:"original.pdf",sha256:hash(pdf),page:0,dpis:[72,144],annotations:true,user_unit:1}],status:"prepared original only; no runtime result"},null,2)+"\n"};
};
const hash=s=>createHash("sha256").update(s,"utf8").digest("hex");
const b64=s=>Buffer.from(s,"utf8").toString("base64");
const outputs=build(hash,b64,fs.readFileSync(path.join(root,"author-template.cs.txt"),"utf8"));
for(const [name,text]of Object.entries(outputs))fs.writeFileSync(path.join(root,name),text,"utf8");
console.log(JSON.stringify({outputs:Object.entries(outputs).map(([name,text])=>({name,bytes:Buffer.byteLength(text),sha256:hash(text)})),runtime_result:false},null,2));
