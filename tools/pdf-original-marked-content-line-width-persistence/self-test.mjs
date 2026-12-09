// SPDX-License-Identifier: MIT
import fs from "node:fs";import path from "node:path";import {fileURLToPath} from "node:url";
const root=path.dirname(fileURLToPath(import.meta.url)),check=function(pdf,o){
 const assert=(x,m)=>{if(!x)throw Error(m);};
 const xref=Number(pdf.match(/startxref\n(\d+)\n/)[1]);assert(pdf.slice(xref).startsWith("xref\n"),"startxref");
 const offsets=pdf.match(/xref\n0 5\n([\s\S]*?)trailer/)[1].trim().split("\n").slice(1).map(s=>Number(s.slice(0,10)));assert(offsets.length===4&&offsets.every((n,i)=>pdf.slice(n).startsWith(`${i+1} 0 obj\n`)),"offsets");
 const m=pdf.match(/\/Length (\d+) >>\nstream\n/),length=Number(m[1]);assert(pdf.slice(m.index+m[0].length+length,m.index+m[0].length+length+10)==="\nendstream","stream");
 const geometry=model=>{const out=[[16,144,24,8]];for(let i=0;i<5;i++){let width=[12,12,4,12,4][i];if(model==="emc_restores_line_width"&&i===0)width=4;if(model==="q_restore_omitted_control"&&i===2)width=12;out.push([[16,144,272,400,528][i],42,96,12],[[16,144,272,400,528][i],96-width/2,96,width]);}return out;};
 for(let i=0;i<o.regions.length;i++){const[x,y,w,h]=o.regions[i].rect;assert(x>=0&&y>=0&&x+w<=640&&y+h<=160,"guard bounds");for(let j=0;j<i;j++){const[a,b,c,d]=o.regions[j].rect;assert(!(x<a+c&&a<x+w&&y<b+d&&b<y+h),"overlap");}}
 const grade=(s,model="correct",flip=false,alter=false)=>{const rects=geometry(model);let wrong=0,visits=0;for(const r of o.regions){const[x,y,w,h]=r.rect;for(let yy=y*s;yy<(y+h)*s;yy++)for(let xx=x*s;xx<(x+w)*s;xx++){const a=(xx+.5)/s,b=flip?160-(yy+.5)/s:(yy+.5)/s;let v=rects.some(([l,t,w,h])=>a>=l&&a<l+w&&b>=t&&b<t+h)?0:255;if(alter&&xx===36*s&&yy===91*s)v=255-v;wrong+=r.rgb.some(c=>c!==v)?1:0;visits++;}}return{wrong,visits};};
 const rows=[];for(const s of [1,2]){const good=grade(s),bad=grade(s,"correct",true),alter=grade(s,"correct",false,true);assert(good.wrong===0&&good.visits===49888*s*s,"geometry");assert(bad.wrong>0&&alter.wrong===1,"negative scorer controls");const models={};for(const[n,m]of Object.entries(o.models)){const q=grade(s,n);assert(q.wrong===m["wrong"+s*72],"model");models[n]=q.wrong;}rows.push({dpi:s*72,...good,wrong_origin:bad.wrong,altered_interior:alter.wrong,models});}
 return{status:"Synthetic geometry checks only; no rendered PDF evidence",objects:4,xref_offsets:offsets,startxref:xref,stream_length:length,regions:o.regions.length,disjoint:true,rows};
};
console.log(JSON.stringify(check(fs.readFileSync(path.join(root,"original.pdf"),"utf8"),JSON.parse(fs.readFileSync(path.join(root,"oracle.json"),"utf8"))),null,2));
