// SPDX-License-Identifier: MIT
import fs from "node:fs";import path from "node:path";import {fileURLToPath} from "node:url";
const root=path.dirname(fileURLToPath(import.meta.url)),check=function(pdf,o){
const assert=(c,m)=>{if(!c)throw Error(m);};
assert(pdf.startsWith("%PDF-1.7\n")&&/^[\x00-\x7f]*$/.test(pdf),"ASCII PDF1.7");
const sx=Number(pdf.match(/startxref\n(\d+)\n/)[1]);assert(pdf.slice(sx,sx+5)==="xref\n","startxref");
const entries=pdf.slice(sx).match(/\n(\d{10}) 00000 n /g).map(x=>Number(x.slice(1,11)));assert(entries.length===6,"six objects");
entries.forEach((off,i)=>assert(pdf.slice(off,off+8)===`${i+1} 0 obj\n`,"object offset"));
const lengths=[];for(const m of pdf.matchAll(/\/Length (\d+) >>\nstream\n/g)){const n=Number(m[1]),start=m.index+m[0].length;assert(pdf.slice(start+n,start+n+10)==="\nendstream","stream length");lengths.push(n);}assert(lengths.length===3,"three streams");
assert(pdf.includes("/XObject << /Mark#41 5 0 R /MarkB 6 0 R >>"),"complete legal dictionary");
const decode=n=>n.replace(/#([0-9a-fA-F]{2})/g,(_,hex)=>String.fromCharCode(parseInt(hex,16)));
assert(decode("Mark#41")==="MarkA"&&decode("Mark#42")==="MarkB","name byte identity");
const operands=[...pdf.matchAll(/\/(Mark(?:A|B|#41|#42)) Do/g)].map(m=>m[1]);assert(JSON.stringify(operands)==='["MarkA","Mark#41","MarkB","Mark#42"]',"four operands");
for(let i=0;i<o.regions.length;i++){const a=o.regions[i].rect;assert(a.every(Number.isInteger)&&a[0]>=0&&a[1]>=0&&a[2]>0&&a[3]>0&&a[0]+a[2]<=o.width&&a[1]+a[3]<=o.height,"bounds");
for(let j=0;j<i;j++){const b=o.regions[j].rect;assert(!(a[0]<b[0]+b[2]&&b[0]<a[0]+a[2]&&a[1]<b[1]+b[3]&&b[1]<a[1]+a[3]),"nonoverlap");}}
const origins=[16,96,176,256,336,416];
const ink=(x,y,model)=>{
if(x>=16&&x<40&&y>=112&&y<120)return true;
for(let i=0;i<6;i++){let u=x-origins[i],v=y-32;if(u<0||v<0||u>=64||v>=64)continue;if(o.models[model]?.blank_panels.includes(i))return false;const a=i<2||i===4;return a?(u<16||v<16):(u>=48||v>=48);}
return false;};
const grade=(scale,model,flipped=false,altered=false)=>{
let visits=0,wrong=0,perRegion=[];
for(const r of o.regions){let n=0;const[x,y,w,h]=r.rect;
for(let yy=y*scale;yy<(y+h)*scale;yy++)for(let xx=x*scale;xx<(x+w)*scale;xx++){let v=ink((xx+.5)/scale,flipped?o.height-(yy+.5)/scale:(yy+.5)/scale,model)?0:255;if(altered&&xx===o.regions[0].rect[0]*scale&&yy===o.regions[0].rect[1]*scale)v=255-v;visits++;if(v!==r.rgb[0])n++;}
wrong+=n;perRegion.push({name:r.name,wrong:n});}return{visits,wrong,perRegion};};
const rows=[];
for(const s of[1,2]){const a=grade(s,null),wrongOrigin=grade(s,null,true),changed=grade(s,null,false,true);
assert(a.wrong===0&&a.visits===39776*s*s,"independent shape geometry");assert(wrongOrigin.wrong>0&&changed.wrong===1,"negative scoring");
const models={};for(const[n,m]of Object.entries(o.models)){const q=grade(s,n);assert(q.wrong===m["wrong"+s*72],"wrong model oracle");models[n]=q.wrong;}
rows.push({dpi:s*72,visits:a.visits,wrong:a.wrong,wrong_origin:wrongOrigin.wrong,altered_interior:changed.wrong,models});}
const complete=rs=>rs.length===6&&new Set(rs.map(r=>r.engine+":"+r.dpi)).size===6&&["pdfium","pdfjs","mupdf"].every(e=>[72,144].every(d=>rs.some(r=>r.engine===e&&r.dpi===d)));
const all=["pdfium","pdfjs","mupdf"].flatMap(engine=>[72,144].map(dpi=>({engine,dpi})));assert(complete(all)&&!complete(all.slice(1)),"missing engine");
const size=(w,h,s)=>w===o.width*s&&h===o.height*s;assert(size(496,128,1)&&!size(992,256,1),"wrong scale");
return{status:"hosted deterministic analytic checks only; not native parser/compiler or PDF-rendered evidence",objects:6,xref_offsets:entries,startxref:sx,stream_lengths:lengths,regions:o.regions.length,disjoint:true,name_escapes_checked:true,rows,missing_engine_rejected:true,wrong_scale_rejected:true};};
console.log(JSON.stringify(check(fs.readFileSync(path.join(root,"original.pdf"),"utf8"),JSON.parse(fs.readFileSync(path.join(root,"oracle.json"),"utf8"))),null,2));
