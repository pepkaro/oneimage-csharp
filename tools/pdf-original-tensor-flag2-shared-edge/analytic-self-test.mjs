// SPDX-License-Identifier: MIT
export function check(model,oracle,pdf) {
 const B=t=>[(1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3];
 const tensor=(p,u,v)=>{const a=B(u),b=B(v);return [0,1].map(c=>model.stream_order.reduce((s,[i,j],k)=>s+a[i]*b[j]*p[k][c],0));};
 const triangle=(p,a,b,c)=>{const cross=(a,b,p)=>(b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]),q=[cross(a,b,p),cross(b,c,p),cross(c,a,p)];return q.every(t=>t>=-1e-8)||q.every(t=>t<=1e-8);};
 for(let i=0;i<=8;i++)for(let j=0;j<=8;j++){
  const u=i/8,v=j/8,a=tensor(model.first_patch_points,u,v),b=tensor(model.explicit_second_patch_points,u,v);
  if(Math.abs(a[0]-(24+60*u))>1e-9||Math.abs(a[1]-(24+72*v))>1e-9||Math.abs(b[0]-(84+60*u))>1e-9||Math.abs(b[1]-(96-72*v))>1e-9)throw Error("Tensor surface formula");
 }
 const seen=new Set();
 for(const r of oracle.regions){const[x,y,w,h]=r.rect;if(x<0||y<0||x+w>560||y+h>136||w<=0||h<=0)throw Error("Guard bounds");
  for(let yy=y;yy<y+h;yy++)for(let xx=x;xx<x+w;xx++){const k=yy*560+xx;if(seen.has(k))throw Error("Guard overlap");seen.add(k);}
 }
 // This literal oracle is a union of independent page-space rectangles,
 // not a decoder/tessellation-derived expected bitmap.
 const flat=(x,y,omit=false)=>{if(16<=x&&x<40&&120<=y&&y<128)return 0;
  for(const [p,base]of [[0,16],[1,200],[2,384]])if(base+24<=x&&x<base+144&&24<=y&&y<96&&!(omit&&p===0&&x>=base+84))return 0;
  return 255;
 };
 const rows=[];
 for(const s of [1,2]){let visits=0,wrong=0,inverted=0,wrongScale=0,missingPatch=0,alteredInterior=0;
  for(const r of oracle.regions){const[x,y,w,h]=r.rect;
   for(let yy=y*s;yy<(y+h)*s;yy++)for(let xx=x*s;xx<(x+w)*s;xx++){
    visits++;const ax=(xx+.5)/s,ay=(yy+.5)/s;
    wrong+=flat(ax,ay)!==r.rgb[0];inverted+=flat(ax,136-ay)!==r.rgb[0];wrongScale+=flat(ax/2,ay/2)!==r.rgb[0];missingPatch+=flat(ax,ay,true)!==r.rgb[0];alteredInterior+=(xx===44*s&&yy===28*s?255:flat(ax,ay))!==r.rgb[0];
   }
  }
  if(wrong||visits!==model.visits72*s*s||!inverted||!wrongScale||missingPatch!==3328*s*s||alteredInterior!==1)throw Error("Independent flat oracle");
  rows.push({dpi:72*s,visits,wrong,wrong_origin:inverted,wrong_scale:wrongScale,omit_continued_patch_wrong:missingPatch,one_changed_interior_pixel_wrong:alteredInterior});
 }
 const edgeProbes=[];
 for(const div of [32,64])for(const s of [1,2])for(const flag of [1,2,3]){
  const old=model.first_patch_points,edge=flag===1?old.slice(3,7):flag===2?old.slice(6,10):[old[9],old[10],old[11],old[0]];
  const p=[...edge,...model.continued_supplied_points],grid=Array.from({length:div+1},(_,j)=>Array.from({length:div+1},(_,i)=>tensor(p,i/div,j/div)));
  const covered=q=>{for(let j=0;j<div;j++)for(let i=0;i<div;i++)if(triangle(q,grid[j][i],grid[j][i+1],grid[j+1][i])||triangle(q,grid[j][i+1],grid[j+1][i+1],grid[j+1][i]))return true;return false;};
  const low=[(Math.floor(90*s)+.5)/s,(Math.floor(30*s)+.5)/s],high=[(Math.floor(90*s)+.5)/s,(Math.floor(89*s)+.5)/s],a=covered(low),b=covered(high);
  if(a!==(flag!==1)||b!==(flag!==3))throw Error("Wrong-edge distinction");
  edgeProbes.push({dpi:72*s,divisions:div,flag,low:{point:low,covered:a},high:{point:high,covered:b}});
 }
 const want=new Set(["pdfium72","pdfium144","pdfjs72","pdfjs144","mupdf72","mupdf144"]);
 const complete=a=>a.length===6&&new Set(a).size===6&&a.every(x=>want.has(x));
 if(!complete([...want])||complete([...want].slice(1))||complete([...want].slice(0,5).concat("pdfium72")))throw Error("Capture-set gate");
 if(!/^[\x00-\x7f]*$/.test(pdf)||!model.xref_offsets.every((n,i)=>pdf.slice(n).startsWith((i+1)+" 0 obj\n"))||!pdf.slice(model.startxref).startsWith("xref\n"))throw Error("ASCII object offsets");
 const streams=[];const re=/<< ([^\n]*?)\/Length (\d+) >>\nstream\n/g;let m;
 while((m=re.exec(pdf))){const start=re.lastIndex,length=Number(m[2]),data=pdf.slice(start,start+length);if(pdf.slice(start+length,start+length+9)!=="endstream")throw Error("Stream length");streams.push({length,data,hex:m[1].includes("ASCIIHexDecode")});}
 if(streams.length!==3||streams[1].data.trim()!==model.subject_hex||streams[2].data.trim()!==model.control_hex)throw Error("Stream binding");
 for(const [i,n] of [[1,64],[2,74]])if((streams[i].data.trim().length-1)/2!==n||!/^[0-9a-f]+>\n$/.test(streams[i].data))throw Error("Complete even hex records");
 return {synthetic_only:true,not_native_PDF_evidence:true,rectangular_tensor_surfaces_verified:true,constant_nonzero_jacobians:[4320,-4320],disjoint_guards:oracle.regions.length,rows,edge_choice_model_probes:edgeProbes,wrong_origin_rejected:true,wrong_scale_rejected:true,altered_interior_rejected:true,missing_engine_rejected:true,duplicate_engine_rejected:true,ascii_structure:{objects:6,streams:streams.length,all_offsets_and_lengths_match:true},native_capture_count:0,product_execution_count:0};
}

// Node replay is an analytic self-test, not a PDF parser or renderer.
import fs from "node:fs";
const P=new URL(".",import.meta.url);
const result=check(JSON.parse(fs.readFileSync(new URL("model-proof.json",P),"utf8")),JSON.parse(fs.readFileSync(new URL("oracle.json",P),"utf8")),fs.readFileSync(new URL("original.pdf",P),"utf8"));
fs.writeFileSync(new URL("analytic-node-check.json",P),JSON.stringify({...result,execution_environment:"Node analytic replay; not native PDF evidence"},null,2)+"\n");
console.log(JSON.stringify({synthetic_only:true,not_native_PDF_evidence:true,guards:result.disjoint_guards,rows:result.rows}));
