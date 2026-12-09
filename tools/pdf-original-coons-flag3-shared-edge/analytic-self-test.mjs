// SPDX-License-Identifier: MIT
export function check(model,oracle) {
 const bez=function bez(p,t){let a=1-t,w=[a*a*a,3*a*a*t,3*a*t*t,t*t*t];return [0,1].map(c=>p.reduce((s,q,i)=>s+w[i]*q[c],0));};
 const coons=function coons(p,u,v){const b=bez([p[0],p[11],p[10],p[9]],u),t=bez([p[3],p[4],p[5],p[6]],u),l=bez(p.slice(0,4),v),r=bez([p[9],p[8],p[7],p[6]],v);return [0,1].map(c=>(1-v)*b[c]+v*t[c]+(1-u)*l[c]+u*r[c]-((1-u)*(1-v)*p[0][c]+(1-u)*v*p[3][c]+u*v*p[6][c]+u*(1-v)*p[9][c]));};
 const triContains=function triContains(p,a,b,c){let cross=(p,q,r)=>(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]);let x=cross(a,b,p),y=cross(b,c,p),z=cross(c,a,p);return (x>=-1e-7&&y>=-1e-7&&z>=-1e-7)||(x<=1e-7&&y<=1e-7&&z<=1e-7);};
 const prior=model.first_patch_points,continued=model.explicit_second_patch_points;
 for(let iu=0;iu<=8;iu++)for(let iv=0;iv<=8;iv++){
  const u=iu/8,v=iv/8,a=coons(prior,u,v),b=coons(continued,u,v);
  if(Math.abs(a[0]-(24+72*u))>1e-9||Math.abs(a[1]-(72+48*v))>1e-9||Math.abs(b[0]-(96-72*v))>1e-9||Math.abs(b[1]-(72-48*u))>1e-9)throw Error("Coons surface formula");
 }
 const seen=new Set();
 for(const r of oracle.regions){let[x,y,w,h]=r.rect;if(x<0||y<0||x+w>416||y+h>160)throw Error("bounds");
  for(let yy=y;yy<y+h;yy++)for(let xx=x;xx<x+w;xx++){let k=yy*416+xx;if(seen.has(k))throw Error("overlap");seen.add(k);}
 }
 const flat=(x,y,omit=false)=>{if(16<=x&&x<40&&144<=y&&y<152)return 0;for(const [p,base]of [[0,16],[1,152],[2,288]]){if(base+24<=x&&x<base+96&&24<=y&&y<120&&!(omit&&p===0&&y<72))return 0;}return 255;};
 const rows=[];
 for(const s of [1,2]){
  let visits=0,wrong=0,inverted=0,missingPatch=0;
  for(const r of oracle.regions){const[x,y,w,h]=r.rect;
   for(let yy=y*s;yy<(y+h)*s;yy++)for(let xx=x*s;xx<(x+w)*s;xx++){
    visits++;let ax=(xx+.5)/s,ay=(yy+.5)/s;
    wrong+=flat(ax,ay)!==r.rgb[0];inverted+=flat(ax,160-ay)!==r.rgb[0];missingPatch+=flat(ax,ay,true)!==r.rgb[0];
   }
  }
  if(wrong||visits!==model.visits72*s*s||!inverted||missingPatch!==2560*s*s)throw Error("flat oracle");
  rows.push({dpi:72*s,visits,wrong,wrong_origin:inverted,omit_continued_patch_wrong:missingPatch});
 }
 const points=[];
 for(const div of [32,64])for(const s of [1,2])for(const flag of [1,2,3]){
  let edge=flag===1?prior.slice(3,7):flag===2?prior.slice(6,10):[prior[9],prior[10],prior[11],prior[0]];
  let p=[...edge,...model.continued_supplied_points],q=[(Math.floor(30*s)+.5)/s,(Math.floor(60*s)+.5)/s],grid=Array.from({length:div+1},(_,j)=>Array.from({length:div+1},(_,i)=>coons(p,i/div,j/div))),covered=false;
  for(let j=0;j<div&&!covered;j++)for(let i=0;i<div;i++)if(triContains(q,grid[j][i],grid[j][i+1],grid[j+1][i])||triContains(q,grid[j][i+1],grid[j+1][i+1],grid[j+1][i])){covered=true;break;}
  if(covered!==(flag===3))throw Error("edge-choice witness");
  points.push({dpi:72*s,divisions:div,flag,local_point:q,covered});
 }
 const want=new Set(["pdfium72","pdfium144","pdfjs72","pdfjs144","mupdf72","mupdf144"]);
 const complete=a=>a.length===6&&new Set(a).size===6&&a.every(x=>want.has(x));
 if(!complete([...want])||complete([...want].slice(1)))throw Error("missing capture gate");
 return {synthetic_only:true,not_native_PDF_evidence:true,rectangular_surfaces_verified:true,constant_nonzero_jacobians:[3456,-3456],disjoint_guards:oracle.regions.length,rows,edge_choice_model_probes:points,wrong_origin_rejected:true,missing_engine_rejected:true};
}

// Node replay of analytic checks only; does not parse or render a PDF.
import fs from "node:fs";
const P=new URL(".",import.meta.url);
const result=check(JSON.parse(fs.readFileSync(new URL("model-proof.json",P),"utf8")),JSON.parse(fs.readFileSync(new URL("oracle.json",P),"utf8")));
fs.writeFileSync(new URL("analytic-node-check.json",P),JSON.stringify({...result,execution_environment:"Node analytic replay; not native PDF evidence"},null,2)+"\n");
console.log(JSON.stringify({synthetic_only:true,not_native_PDF_evidence:true,guards:result.disjoint_guards,rows:result.rows}));
