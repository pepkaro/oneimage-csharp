// SPDX-License-Identifier: MIT
import fs from "node:fs";
import path from "node:path";
import {fileURLToPath} from "node:url";
const root=path.dirname(fileURLToPath(import.meta.url)),check=function(pdf,o){
 const assert=(v,m)=>{if(!v)throw Error(m);};
 const xr=pdf.match(/xref\n0 9\n([\s\S]*?)trailer/);
 const offsets=xr[1].trim().split("\n").slice(1).map(s=>Number(s.slice(0,10)));
 assert(offsets.length===8 && offsets.every((n,i)=>pdf.slice(n).startsWith(`${i+1} 0 obj\n`)),"xref offsets");
 const sx=Number(pdf.match(/startxref\n(\d+)\n/)[1]);assert(pdf.slice(sx).startsWith("xref\n"),"startxref");
 const streams=[...pdf.matchAll(/\/Length (\d+) >>\nstream\n/g)].map(m=>{const start=m.index+m[0].length,n=Number(m[1]);assert(pdf.slice(start+n,start+n+10)==="\nendstream","stream length");return n;});assert(streams.length===4,"stream count");
 const literal="((X)) Tj";let depth=0,bytes=[];
 for(let i=0;i<literal.length;i++){const c=literal[i];if(c==="("){if(depth++>0)bytes.push(40);}else if(c===")"){if(--depth===0)break;bytes.push(41);}else bytes.push(c.charCodeAt(0));}
 assert(bytes.join()==="40,88,41","balanced literal semantics");
 const rects=[[0,0,8,32],[8,0,8,8],[8,24,8,8],[32,0,24,32],[80,0,8,32],[72,0,8,8],[72,24,8,8]];
 const geometry=[...Array.from([16,144,272,400],x=>rects.map(([a,b,c,d])=>[x+a,112+b,c,d])).flat(),[16,176,24,8]];
 const black=(x,y)=>geometry.some(([a,b,w,h])=>x>=a&&x<a+w&&y>=b&&y<b+h);
 const count=(s,flip=false,alter=false)=>{let wrong=0,visits=0;for(const r of o.regions){const[x,y,w,h]=r.rect;for(let yy=y*s;yy<(y+h)*s;yy++)for(let xx=x*s;xx<(x+w)*s;xx++){let actual=black((xx+.5)/s,flip?o.height-(yy+.5)/s:(yy+.5)/s)?0:255;if(alter&&xx===18*s&&yy===114*s)actual=255-actual;if(r.rgb.some(v=>v!==actual))wrong++;visits++;}}return{wrong,visits};};
 for(let i=0;i<o.regions.length;i++){const[x,y,w,h]=o.regions[i].rect;assert(x>=0&&y>=0&&x+w<=512&&y+h<=192,"guard bounds");for(let j=0;j<i;j++){const[a,b,c,d]=o.regions[j].rect;assert(!(x<a+c&&a<x+w&&y<b+d&&b<y+h),"disjoint guards");}}
 const results=[1,2].map(s=>{const good=count(s),origin=count(s,true),alter=count(s,false,true);assert(good.wrong===0&&good.visits===55968*s*s,"flat geometry agreement");assert(origin.wrong>0&&alter.wrong===1,"negative scoring controls");return{dpi:72*s,...good,wrong_origin:origin.wrong,altered_interior:alter.wrong};});
 const models={};for(const[n,m]of Object.entries(o.models)){let wrong=0;for(const r of o.regions){const expected=m.overrides[r.name]??r.rgb;if(expected.join()!==r.rgb.join())wrong+=r.rect[2]*r.rect[3];}assert(wrong===m.wrong72&&wrong*4===m.wrong144&&wrong>0,"omission models");models[n]={wrong72:wrong,wrong144:wrong*4};}
 const validRows=rows=>rows.length===6&&new Set(rows.map(r=>r.engine+":"+r.dpi)).size===6&&["pdfium","mupdf","pdfjs"].every(e=>[72,144].every(d=>rows.some(r=>r.engine===e&&r.dpi===d)));
 const rows=["pdfium","mupdf","pdfjs"].flatMap(engine=>[72,144].map(dpi=>({engine,dpi})));
 assert(validRows(rows)&&!validRows(rows.slice(1))&&!validRows([...rows.slice(1),rows[1]]),"missing/duplicate capture control");
 const sizeMatches=(w,h,s)=>w===512*s&&h===192*s;assert(sizeMatches(512,192,1)&&!sizeMatches(1024,384,1),"scale control");
 return{status:"synthetic analytic checks only; not PDF-rendered evidence",objects:8,xref_offsets:offsets,startxref:sx,stream_lengths:streams,parsed_bytes:bytes,regions:57,disjoint:true,results,models,wrong_scale_rejected:true,missing_engine_rejected:true,duplicate_engine_rejected:true};
};
const result=check(fs.readFileSync(path.join(root,"original.pdf"),"utf8"),JSON.parse(fs.readFileSync(path.join(root,"oracle.json"),"utf8")));
console.log(JSON.stringify(result,null,2));
