// SPDX-License-Identifier: MIT
import fs from "node:fs";import path from "node:path";import {fileURLToPath} from "node:url";
const root=path.dirname(fileURLToPath(import.meta.url)),check=function(pdf,o){
 const assert=(v,m)=>{if(!v)throw Error(m);};
 const sx=Number(pdf.match(/startxref\n(\d+)\n/)[1]);assert(pdf.slice(sx).startsWith("xref\n"),"startxref");
 const offsets=pdf.match(/xref\n0 6\n([\s\S]*?)trailer/)[1].trim().split("\n").slice(1).map(s=>Number(s.slice(0,10)));assert(offsets.length===5&&offsets.every((n,i)=>pdf.slice(n).startsWith(`${i+1} 0 obj\n`)),"xref offsets");
 const lengths=[...pdf.matchAll(/\/Length (\d+) >>\nstream\n/g)].map(m=>{const n=Number(m[1]),p=m.index+m[0].length;assert(pdf.slice(p+n,p+n+10)==="\nendstream","stream length");return n;});assert(lengths.length===2,"streams");
 for(let i=0;i<o.regions.length;i++){const[x,y,w,h]=o.regions[i].rect;assert(x>=0&&y>=0&&x+w<=640&&y+h<=160,"guard bounds");for(let j=0;j<i;j++){const[a,b,c,d]=o.regions[j].rect;assert(!(x<a+c&&a<x+w&&y<b+d&&b<y+h),"guard overlap");}}
 const black=(x,y,model="correct")=>{if(x>=16&&x<40&&y>=144&&y<152)return true;if(y<48||y>=112)return false;for(let i=0;i<5;i++){const a=x-[16,144,272,400,528][i];if(a<0||a>=96)continue;let stripe=i===0||i===2||i===4;if(model==="gray_shortcut_keeps_pattern"&&i===1)stripe=true;if(model==="reselected_patch_solid"&&i===2)stripe=false;return !stripe||a%16<8;}return false;};
 const grade=(s,model="correct",flip=false,alter=false)=>{let wrong=0,visits=0;for(const r of o.regions){const[x,y,w,h]=r.rect;for(let yy=y*s;yy<(y+h)*s;yy++)for(let xx=x*s;xx<(x+w)*s;xx++){let v=black((xx+.5)/s,flip?160-(yy+.5)/s:(yy+.5)/s,model)?0:255;if(alter&&xx===154*s&&yy===68*s)v=255-v;wrong+=r.rgb.some(q=>q!==v)?1:0;visits++;}}return{wrong,visits};};
 const rows=[];for(const s of [1,2]){const a=grade(s),b=grade(s,"correct",true),c=grade(s,"correct",false,true);assert(a.wrong===0&&a.visits===40280*s*s,"analytic geometry");assert(b.wrong>0&&c.wrong===1,"negative scoring");const models={};for(const[n,m]of Object.entries(o.models)){const r=grade(s,n);assert(r.wrong===m["wrong"+s*72],"counterfactual");models[n]=r.wrong;}rows.push({dpi:s*72,...a,wrong_origin:b.wrong,altered_interior:c.wrong,models});}
 const rowsValid=rs=>rs.length===6&&new Set(rs.map(r=>r.engine+":"+r.dpi)).size===6&&["pdfium","pdfjs","mupdf"].every(e=>[72,144].every(d=>rs.some(r=>r.engine===e&&r.dpi===d)));
 const views=["pdfium","pdfjs","mupdf"].flatMap(engine=>[72,144].map(dpi=>({engine,dpi})));assert(rowsValid(views)&&!rowsValid(views.slice(1)),"missing engine control");const sizeMatches=(w,h,s)=>w===o.width*s&&h===o.height*s;assert(sizeMatches(640,160,1)&&!sizeMatches(1280,320,1),"wrong scale");
 return{status:"Synthetic analytic checks only; not PDF-rendered evidence",objects:5,xref_offsets:offsets,startxref:sx,stream_lengths:lengths,regions:o.regions.length,disjoint:true,rows,missing_engine_rejected:true,wrong_scale_rejected:true};
};
console.log(JSON.stringify(check(fs.readFileSync(path.join(root,"original.pdf"),"utf8"),JSON.parse(fs.readFileSync(path.join(root,"oracle.json"),"utf8"))),null,2));
