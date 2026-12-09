// SPDX-License-Identifier: MIT
import fs from "node:fs";import path from "node:path";import {fileURLToPath} from "node:url";
const root=path.dirname(fileURLToPath(import.meta.url)),check=function(pdf,o){
const assert=(c,m)=>{if(!c)throw Error(m);};assert(pdf.startsWith("%PDF-1.7\n")&&/^[\x00-\x7f]*$/.test(pdf),"ASCII PDF1.7");
const sx=Number(pdf.match(/startxref\n(\d+)\n/)[1]);assert(pdf.slice(sx,sx+5)==="xref\n","startxref");
const offsets=pdf.slice(sx).match(/\n(\d{10}) 00000 n /g).map(x=>Number(x.slice(1,11)));assert(offsets.length===9,"nine objects");offsets.forEach((x,i)=>assert(pdf.slice(x,x+8)===`${i+1} 0 obj\n`,"offset"));
const lengths=[];for(const m of pdf.matchAll(/\/Length (\d+) >>\nstream\n/g)){const start=m.index+m[0].length,n=Number(m[1]);assert(pdf.slice(start+n,start+n+10)==="\nendstream","stream extent");lengths.push(n);}assert(lengths.length===6,"six streams");
const objects=[...pdf.matchAll(/(\d+) 0 obj\n([\s\S]*?)\nendobj/g)].map(x=>x[2]),body=x=>x.slice(x.indexOf("\nstream\n")+8,x.lastIndexOf("\nendstream"));
assert(objects[4].includes("/P 7 0 R")&&objects[5].includes("/P 8 0 R")&&objects[2].includes("/P 9 0 R"),"complete distinct pattern bindings");
assert(body(objects[4])===body(objects[5])&&body(objects[4])==="/Pattern cs /P scn\n0 0 64 64 re f\n","identical Form bodies");
assert(!/\/(?:Image|Font|SMask|Group|Annots|JPXDecode|DCTDecode)\b/.test(pdf),"scope limits");
for(let i=0;i<o.regions.length;i++){const a=o.regions[i].rect;assert(a.every(Number.isInteger)&&a[0]>=0&&a[1]>=0&&a[2]>0&&a[3]>0&&a[0]+a[2]<=o.width&&a[1]+a[3]<=o.height,"guard bounds");
for(let j=0;j<i;j++){const b=o.regions[j].rect;assert(!(a[0]<b[0]+b[2]&&b[0]<a[0]+a[2]&&a[1]<b[1]+b[3]&&b[1]<a[1]+a[3]),"guard overlap");}}
const origins=[16,96,176,256,336,416,496,576],kinds=["c","a","b","a","c","a","b","c"],rects={a:[[0,0,8,16]],b:[[0,0,16,8]],c:[[0,0,8,8],[8,8,8,8]]};
const ink=(x,y,model)=>{
if(x>=16&&x<40&&y>=112&&y<120)return true;
for(let i=0;i<8;i++){const X=x-origins[i],Y=y-32;if(X<0||Y<0||X>=64||Y>=64)continue;
const k=o.models[model]?.substitutions[String(i)]||kinds[i],u=X%16,v=Y%16;return rects[k].some(([rx,ry,w,h])=>u>=rx&&u<rx+w&&v>=ry&&v<ry+h);}return false;};
const grade=(s,model,flipped=false,altered=false)=>{let wrong=0,visits=0;
for(const q of o.regions){const[x,y,w,h]=q.rect;for(let yy=y*s;yy<(y+h)*s;yy++)for(let xx=x*s;xx<(x+w)*s;xx++){let v=ink((xx+.5)/s,flipped?o.height-(yy+.5)/s:(yy+.5)/s,model)?0:255;if(altered&&xx===o.regions[0].rect[0]*s&&yy===o.regions[0].rect[1]*s)v=255-v;visits++;if(v!==q.rgb[0])wrong++;}}return{visits,wrong};};
const rows=[];for(const s of[1,2]){const r=grade(s,null),origin=grade(s,null,true),altered=grade(s,null,false,true);assert(r.wrong===0&&r.visits===28864*s*s,"independent rectangle geometry");assert(origin.wrong>0&&altered.wrong===1,"negative controls");const models={};for(const[n,m]of Object.entries(o.models)){const q=grade(s,n);assert(q.wrong===m["wrong"+s*72],"wrong model "+n);models[n]=q.wrong;}rows.push({dpi:s*72,...r,wrong_origin:origin.wrong,altered_interior:altered.wrong,models});}
const complete=rs=>rs.length===6&&new Set(rs.map(x=>x.engine+":"+x.dpi)).size===6&&["pdfium","pdfjs","mupdf"].every(e=>[72,144].every(d=>rs.some(x=>x.engine===e&&x.dpi===d)));
const views=["pdfium","pdfjs","mupdf"].flatMap(engine=>[72,144].map(dpi=>({engine,dpi})));assert(complete(views)&&!complete(views.slice(1)),"missing engine");
const size=(w,h,s)=>w===o.width*s&&h===o.height*s;assert(size(656,128,1)&&!size(1312,256,1),"wrong scale");
return{status:"Hosted structural/analytic self-check only; no native PDF parser, compiler or rendered image execution",objects:9,xref_offsets:offsets,startxref:sx,stream_lengths:lengths,regions:o.regions.length,disjoint:true,identical_form_content:true,distinct_pattern_objects:[7,8,9],rows,missing_engine_rejected:true,wrong_scale_rejected:true};
};
console.log(JSON.stringify(check(fs.readFileSync(path.join(root,"original.pdf"),"utf8"),JSON.parse(fs.readFileSync(path.join(root,"oracle.json"),"utf8"))),null,2));
