// SPDX-License-Identifier: MIT
import fs from "node:fs";import path from "node:path";import {fileURLToPath} from "node:url";
const root=path.dirname(fileURLToPath(import.meta.url)),check=function(pdf,o){
const assert=(c,m)=>{if(!c)throw Error(m);};assert(pdf.startsWith("%PDF-1.7\n")&&/^[\x00-\x7f]*$/.test(pdf),"ASCII PDF1.7");
const sx=Number(pdf.match(/startxref\n(\d+)\n/)[1]);assert(pdf.slice(sx,sx+5)==="xref\n","xref");
const offsets=pdf.slice(sx).match(/\n(\d{10}) 00000 n /g).map(x=>Number(x.slice(1,11)));assert(offsets.length===6,"six objects");offsets.forEach((x,i)=>assert(pdf.slice(x,x+8)===`${i+1} 0 obj\n`,"object offset"));
const lengths=[];for(const m of pdf.matchAll(/\/Length (\d+) >>\nstream\n/g)){const start=m.index+m[0].length,n=Number(m[1]);assert(pdf.slice(start+n,start+n+10)==="\nendstream","stream length");lengths.push(n);}assert(lengths.length===2,"two streams");
assert(pdf.includes("/Widths [1000] /Resources << >>")&&pdf.includes("1000 0 0 0 1000 1000 d1\n0 0 1000 1000 re f\n"),"complete matching Type3 metrics");
assert(pdf.includes("(A) Tj /F 40 Tf (A) Tj /F 20 Tf (A) Tj ET"),"font-size changes within one text object");
assert(!/\/(?:Image|SMask|Group|Annots|Pattern|XObject|JPXDecode|DCTDecode)\b/.test(pdf),"independent scope");
for(let i=0;i<o.regions.length;i++){const a=o.regions[i].rect;assert(a.every(Number.isInteger)&&a[0]>=0&&a[1]>=0&&a[2]>0&&a[3]>0&&a[0]+a[2]<=o.width&&a[1]+a[3]<=o.height,"bounds");for(let j=0;j<i;j++){const b=o.regions[j].rect;assert(!(a[0]<b[0]+b[2]&&b[0]<a[0]+a[2]&&a[1]<b[1]+b[3]&&b[1]<a[1]+a[3]),"overlap");}}
const bases=[16,144,272],sizes=[20,40,20],correct=[0,26,72];
const ink=(x,y,model)=>{if(x>=16&&x<40&&y>=112&&y<120)return true;
for(let p=0;p<3;p++){const positions=p===0&&o.models[model]?o.models[model].subject_origins:correct;for(let i=0;i<3;i++){const left=bases[p]+positions[i],top=32+sizes[i];if(x>=left&&x<left+sizes[i]&&y>=32&&y<top)return true;}}return false;};
const grade=(s,model,flip=false,changed=false)=>{let wrong=0,visits=0;for(const q of o.regions){const[x,y,w,h]=q.rect;for(let yy=y*s;yy<(y+h)*s;yy++)for(let xx=x*s;xx<(x+w)*s;xx++){let v=ink((xx+.5)/s,flip?o.height-(yy+.5)/s:(yy+.5)/s,model)?0:255;if(changed&&xx===o.regions[0].rect[0]*s&&yy===o.regions[0].rect[1]*s)v=255-v;visits++;if(v!==q.rgb[0])wrong++;}}return{visits,wrong};};
const rows=[];for(const s of[1,2]){const r=grade(s,null),origin=grade(s,null,true),altered=grade(s,null,false,true);assert(r.wrong===0&&r.visits===22984*s*s,"literal rectangles");assert(origin.wrong>0&&altered.wrong===1,"negative controls");const models={};for(const[n,m]of Object.entries(o.models)){const q=grade(s,n);assert(q.wrong===m["wrong"+s*72],"model "+n);models[n]=q.wrong;}rows.push({dpi:s*72,...r,wrong_origin:origin.wrong,altered_interior:altered.wrong,models});}
const complete=rs=>rs.length===6&&new Set(rs.map(x=>x.engine+":"+x.dpi)).size===6&&["pdfium","pdfjs","mupdf"].every(e=>[72,144].every(d=>rs.some(x=>x.engine===e&&x.dpi===d)));
const views=["pdfium","pdfjs","mupdf"].flatMap(engine=>[72,144].map(dpi=>({engine,dpi})));assert(complete(views)&&!complete(views.slice(1)),"missing engine");
const size=(w,h,s)=>w===o.width*s&&h===o.height*s;assert(size(384,128,1)&&!size(768,256,1),"wrong scale");
return{status:"Hosted structural/analytic controls only; no native parser, compile or rendered PDF evidence",objects:6,xref_offsets:offsets,startxref:sx,stream_lengths:lengths,regions:o.regions.length,disjoint:true,subject_origins:[16,42,88],sizes,tc:6,rows,missing_engine_rejected:true,wrong_scale_rejected:true};
};
console.log(JSON.stringify(check(fs.readFileSync(path.join(root,"original.pdf"),"utf8"),JSON.parse(fs.readFileSync(path.join(root,"oracle.json"),"utf8"))),null,2));
