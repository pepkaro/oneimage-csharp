// SPDX-License-Identifier: MIT
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";
const root=path.dirname(fileURLToPath(import.meta.url));
const H=s=>crypto.createHash("sha256").update(s,"utf8").digest("hex");
const B=s=>Buffer.from(s,"utf8").toString("base64");
const HB=a=>crypto.createHash("sha256").update(Buffer.from(a)).digest("hex");
const build=function build(template,H,B,HB){
 const id="ISO-PNG-PAETH-RGB8-RASTER-01",slug="png-paeth-rgb8-raster";
 const R=[255,0,0],G=[0,255,0],Bl=[0,0,255],W=[255,255,255],K=[0,0,0],C=[0,255,255],M=[255,0,255],Y=[255,255,0];
 const grid=[[[128,128,128],R,G,Bl,W],[[64,64,64],R,C,M,Y],[W,Bl,G,R,C],[K,Y,M,C,W]];
 const raw=grid.flat(2),rows=4,cols=5,bpp=3,stride=15;
 if(raw.length!==60)throw Error("raw length");
 const filtered=[],encBranches={left:0,above:0,upper_left:0},scoredBranches={left:0,above:0,upper_left:0},trace=[];
 function paeth(a,b,c){let p=a+b-c,pa=Math.abs(p-a),pb=Math.abs(p-b),pc=Math.abs(p-c);return pa<=pb&&pa<=pc?["left",a]:pb<=pc?["above",b]:["upper_left",c];}
 for(let y=0;y<rows;y++){filtered.push(4);for(let x=0;x<stride;x++){
  let a=x>=bpp?raw[y*stride+x-bpp]:0,b=y>0?raw[(y-1)*stride+x]:0,c=y>0&&x>=bpp?raw[(y-1)*stride+x-bpp]:0;
  let [branch,pred]=paeth(a,b,c),v=raw[y*stride+x],res=(v-pred+256)%256;
  filtered.push(res);encBranches[branch]++;if(!(x<3&&y<2))scoredBranches[branch]++;
  trace.push({row:y,column:Math.floor(x/3),component:x%3,left:a,above:b,upper_left:c,branch,predictor:pred,decoded:v,residual:res,scored:!(x<3&&y<2)});
 }}
 // Independent inverse for ordinary Paeth and frozen wrong-result models.
 function inverse(kind){
  let out=[];for(let y=0;y<rows;y++)for(let x=0;x<stride;x++){
   const a=x>=bpp?out[y*stride+x-bpp]:0,b=y?out[(y-1)*stride+x]:0,c=y&&x>=bpp?out[(y-1)*stride+x-bpp]:0;
   let predictor=0;
   if(kind==="sub")predictor=a;
   else if(kind==="up")predictor=b;
   else if(kind!=="ignore"){
    if(!(kind==="omit_first_pixel_above"&&x<3)){
     const v=a+b-c,da=Math.abs(v-a),db=Math.abs(v-b),dc=Math.abs(v-c);
     predictor=da<=db&&da<=dc?a:db<=dc?b:c;
    }
   }
   out.push((filtered[y*16+1+x]+predictor)&255);
  }return out;
 }
 if(JSON.stringify(inverse("paeth"))!==JSON.stringify(raw))throw Error("inverse");
 if(Object.values(scoredBranches).some(x=>!x))throw Error("unscored branch");
 let a=1,b=0;for(const v of filtered){a=(a+v)%65521;b=(b+a)%65521;}const adler=((b*65536+a)>>>0);
 const n=filtered.length,zlib=[0x78,0x01,1,n&255,n>>8,(~n)&255,((~n)>>>8)&255,...filtered,adler>>>24,(adler>>>16)&255,(adler>>>8)&255,adler&255];
 const hex=x=>x.map(v=>v.toString(16).padStart(2,"0")).join("").toUpperCase()+">\n";
 const panels=[{id:"paeth",x:16},{id:"raw",x:144},{id:"flat",x:272}],regions=[],ops=["q","1 1 1 rg 0 0 400 144 re f"];
 function region(name,rect,rgb){regions.push({name,rect,rgb});}
 for(const p of panels){
  ops.push(`0 1 0 rg ${p.x-4} 28 108 88 re f`,`1 1 1 rg ${p.x} 32 100 80 re f`);
  if(p.id!=="flat")ops.push(`q 100 0 0 80 ${p.x} 32 cm /${p.id==="paeth"?"Pred":"Raw"} Do Q`);
  else for(let r=0;r<4;r++)for(let c=0;c<5;c++)ops.push(`${grid[r][c].map(v=>v===255?"1":v===0?"0":(v/255).toPrecision(17)).join(" ")} rg ${p.x+c*20} ${32+(3-r)*20} 20 20 re f`);
  for(let r=0;r<4;r++)for(let c=0;c<5;c++)if(!(c===0&&r<2))region(`${p.id}-r${r}-c${c}`,[p.x+c*20+4,32+(3-r)*20+4,12,12],grid[r][c]);
  region(p.id+"-frame",[p.x-3,32,2,80],G);
 }
 region("gap-left",[124,36,12,72],W);region("gap-right",[252,36,12,72],W);
 region("page-bottom",[8,8,368,8],W);region("page-top",[8,124,368,8],W);
 ops.push("0 0 0 rg 384 128 8 8 re f","Q");
 region("orientation-witness",[386,130,4,4],K);
 const visits=regions.reduce((s,p)=>s+p.rect[2]*p.rect[3],0);
 const models={};
 for(const kind of ["ignore","sub","up","omit_first_pixel_above"]){
  let bad=inverse(kind),overrides={},wrong=0,wrongCells=0;
  for(let r=0;r<4;r++)for(let c=0;c<5;c++)if(!(c===0&&r<2)){
   const v=bad.slice(r*15+c*3,r*15+c*3+3);
   if(JSON.stringify(v)!==JSON.stringify(grid[r][c])){overrides[`paeth-r${r}-c${c}`]=v;wrong+=144;wrongCells++;}
  }
  if(wrong<=0)throw Error("negative undiscriminated");
  models[kind]={overrides,wrong72:wrong,wrong144:wrong*4,wrongCells};
 }
 const oracle={schema:1,id,width:400,height:144,coordinate_system:"integer half-open PDF bottom-left rectangles; captures top-row-first",color:"Exact endpoint RGB and opaque white/black/green interiors. Two midgray seed cells per panel are deliberately not scored. No antialiased edges.",annotations:false,raw_top_down_rgb_grid:grid,unscored_cells:[{row:0,column:0},{row:1,column:0}],regions,models,visits72:visits,visits144:visits*4,scope:"Supplemental authored Paeth-to-image raster integration only; existing decoder arithmetic and filter-array alignment retain their prior credit. No upstream visual/manifest claim."};
 const content=ops.join("\n")+"\n",stream=(dict,data)=>`<< ${dict} /Length ${data.length} >>\nstream\n${data}endstream`;
 const common="/Type /XObject /Subtype /Image /Width 5 /Height 4 /ColorSpace /DeviceRGB /BitsPerComponent 8 /Interpolate false";
 const objs=["<< /Type /Catalog /Pages 2 0 R >>","<< /Type /Pages /Count 1 /Kids [3 0 R] >>","<< /Type /Page /Parent 2 0 R /MediaBox [0 0 400 144] /CropBox [0 0 400 144] /Resources << /XObject << /Pred 5 0 R /Raw 6 0 R >> >> /Contents 4 0 R >>",stream("",content),stream(common+" /Filter [/ASCIIHexDecode /FlateDecode] /DecodeParms [null << /Predictor 14 /Colors 3 /BitsPerComponent 8 /Columns 5 >>]",hex(zlib)),stream(common+" /Filter /ASCIIHexDecode",hex(raw))];
 let pdf="%PDF-1.7\n% Original benign MIT Paeth RGB8 raster integration\n",offsets=[0];
 for(let i=0;i<objs.length;i++){offsets.push(pdf.length);pdf+=`${i+1} 0 obj\n${objs[i]}\nendobj\n`;}
 const sx=pdf.length;pdf+=`xref\n0 ${objs.length+1}\n0000000000 65535 f \n`+offsets.slice(1).map(o=>String(o).padStart(10,"0")+" 00000 n \n").join("")+`trailer\n<< /Size ${objs.length+1} /Root 1 0 R >>\nstartxref\n${sx}\n%%EOF\n`;
 if([...pdf].some(v=>v.charCodeAt(0)>127))throw Error("nonASCII");
 const json=x=>JSON.stringify(x,null,2)+"\n",oracleText=json(oracle);
 let source=template.replaceAll("CalculatorSignedIdivTintTests","PngPaethRgb8RasterTests").replaceAll("SignedIntegerQuotientsReachTintPaintingWithoutFlooring","PaethPredictedRgbSamplesReachImagePainting").replaceAll('"7.10.5"','"7.4.4.4"').replaceAll("384 * scale","400 * scale").replaceAll("240 * scale","144 * scale").replaceAll("calculator-signed-idiv-tint",slug).replace("// ISO32000-1:2008 7.10.5/Table42 and8.6.6.4; PLRM3 idiv, printedp605.","// ISO32000-1:2008 7.4.4.3/Table8, 7.4.4.4/Tables9-10 and8.9.3; PNG1.0 6.6.").replace("// Valid signed integer division discards the fractional quotient before tint painting.","// Original RGB8 Paeth samples, predecoded image and independent flat controls.");
 for(const [k,v]of Object.entries({PDF:B(pdf),ORACLE:B(oracleText),PDF_HASH:H(pdf),ORACLE_HASH:H(oracleText),VISITS:String(visits)}))source=source.replaceAll("@@"+k+"@@",v);
 if(source.includes("@@"))throw Error("placeholder");
 const proof={status:"hosted pure authoring and analytic self-checks only; no native PDF parser, zlib decoder, compiler, references or product execution",structure:{objects:6,xref_entries:7,offsets:offsets.slice(1),startxref:sx,ascii:true,stream_lengths:[content.length,hex(zlib).length,hex(raw).length]},prediction:{filter:4,predictor:14,colors:3,bpc:8,columns:5,rows:4,bytes_per_pixel:3,bytes_per_row:15,raw_bytes:raw.length,filtered_bytes:filtered.length,zlib_bytes:zlib.length,branches:encBranches,scored_branches:scoredBranches,trace,raw_sha256:HB(raw),filtered_sha256:HB(filtered),zlib_sha256:HB(zlib),adler32:adler.toString(16).padStart(8,"0"),inverse_matches_literal:true},guards:{regions:regions.length,endpoint_cell_guards:54,visits72:visits,visits144:visits*4,wrong_models:Object.fromEntries(Object.entries(models).map(([k,m])=>[k,{wrong72:m.wrong72,wrong144:m.wrong144,wrong_cells:m.wrongCells}]))},credit:{new_qualified_fixtures:0,new_executed_tests:0,upstream_visual_cases:0}};
 const manifest={schema:1,license:"MIT",cases:[{id:slug,file:"original.pdf",sha256:H(pdf),page:0,dpis:[72,144],width:400,height:144,annotations:false,user_unit:1}]};
 return {"original.pdf":pdf,"oracle.json":oracleText,"PngPaethRgb8RasterTests.cs":source,"manifest.json":json(manifest),"model-proof.json":json(proof)};
};
const outputs=build(fs.readFileSync(path.join(root,"author-template.cs.txt"),"utf8"),H,B,HB);
const frozen=JSON.parse(fs.readFileSync(path.join(root,"public-input-hashes.json"),"utf8"));
for(const [name,s] of Object.entries(outputs)){
 const b=Buffer.from(s,"utf8"),m=frozen.files[name];
 if(!m||b.length!==m.bytes||H(s)!==m.sha256)throw Error("replay mismatch "+name);
}
for(const [name,s] of Object.entries(outputs))fs.writeFileSync(path.join(root,name),s,"utf8");
console.log(JSON.stringify({generated:Object.keys(outputs).length,all_frozen_hashes_match:true}));
