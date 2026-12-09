// SPDX-License-Identifier: MIT
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import {fileURLToPath} from "node:url";
const root=path.dirname(fileURLToPath(import.meta.url));
const output=path.resolve(process.argv[2]||root);
const build=function(template,H,B64){
 const id="ISO-TYPE3-SHARED-IMAGE-RESOURCE-01",slug="type3-shared-image-resource";
 const rgb=[[255,0,0],[0,255,0],[0,0,255],[255,255,255],[0,0,0],[255,255,0]];
 const cells=[[0,0,[255,255,255]],[1,0,[0,0,0]],[2,0,[255,255,0]],[0,1,[255,0,0]],[1,1,[0,255,0]],[2,1,[0,0,255]]];
 const positions=[{xs:[20,116,212],y:40,marker:[255,0,0]},{xs:[32,128,224],y:56,marker:[0,0,255]}];
 const flat=(x,y,w,h,c)=>c.map(v=>v/255).join(" ")+" rg "+[x,y,w,h].join(" ")+" re f";
 const stream=(body,extra="")=>"<< "+extra+" /Length "+body.length+" >>\nstream\n"+body+"\nendstream";
 const contents=positions.map(p=>{
  const a=p.xs.map(x=>flat(x-4,p.y-4,44,32,[255,0,255]));
  a.push("BT /F1 60 Tf 1 0 0 1 "+p.xs[0]+" "+p.y+" Tm (A) Tj ET");
  a.push("q 36 0 0 24 "+p.xs[1]+" "+p.y+" cm /DirectTile Do Q");
  for(const [ix,iy,c] of cells)a.push(flat(p.xs[2]+12*ix,p.y+12*iy,12,12,c));
  a.push(flat(276,104,8,8,p.marker)); return a.join("\n");
 });
 const objects=[
 "<< /Type /Catalog /Pages 2 0 R >>",
 "<< /Type /Pages /Count 2 /Kids [3 0 R 4 0 R] >>",
 ...[5,6].map(n=>"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 292 120] /CropBox [0 0 292 120] /Resources << /Font << /F1 7 0 R >> /XObject << /DirectTile 9 0 R >> >> /Contents "+n+" 0 R >>"),
 ...contents.map(x=>stream(x)),
 "<< /Type /Font /Subtype /Type3 /FontBBox [0 0 600 400] /FontMatrix [.001 0 0 .001 0 0] /CharProcs << /ownedTile 8 0 R >> /Encoding << /Type /Encoding /Differences [65 /ownedTile] >> /FirstChar 65 /LastChar 65 /Widths [700] /Resources << /XObject << /Tile 9 0 R >> >> >>",
 stream("700 0 d0\nq 600 0 0 400 0 0 cm /Tile Do Q"),
 stream(rgb.flat().map(v=>v.toString(16).padStart(2,"0")).join("")+">","/Type /XObject /Subtype /Image /Width 3 /Height 2 /BitsPerComponent 8 /ColorSpace /DeviceRGB /Interpolate false /Filter /ASCIIHexDecode")
 ];
 let pdf="%PDF-1.7\n% Original MIT shared Type3 image resource\n", offsets=[0];
 objects.forEach((o,i)=>{offsets.push(pdf.length);pdf+=(i+1)+" 0 obj\n"+o+"\nendobj\n";});
 const xref=pdf.length;pdf+="xref\n0 "+(objects.length+1)+"\n0000000000 65535 f \n"+offsets.slice(1).map(n=>String(n).padStart(10,"0")+" 00000 n \n").join("")+"trailer\n<< /Size "+(objects.length+1)+" /Root 1 0 R >>\nstartxref\n"+xref+"\n%%EOF\n";
 const pages=positions.map((p,page)=>{
  const regions=[];
  for(let panel=0;panel<3;panel++){
   const x=p.xs[panel],label=["glyph","direct-image","flat"][panel];
   for(const [ix,iy,c] of cells)regions.push({name:label+"-"+ix+"-"+iy,rect:[x+12*ix+3,p.y+12*iy+3,6,6],rgb:c});
   regions.push({name:label+"-left-underpaint",rect:[x-3,p.y+3,2,18],rgb:[255,0,255]});
   regions.push({name:label+"-top-underpaint",rect:[x+3,p.y+25,30,2],rgb:[255,0,255]});
   regions.push({name:label+"-left-white-exterior",rect:[x-8,p.y+3,2,18],rgb:[255,255,255]});
  }
  regions.push({name:"page-identity-marker",rect:[278,106,4,4],rgb:p.marker});
  regions.push({name:"page-white",rect:[4,4,8,8],rgb:[255,255,255]});
  return {page,width:292,height:120,visits72:regions.reduce((a,r)=>a+r.rect[2]*r.rect[3],0),regions};
 });
 const oracle=JSON.stringify({schema:1,id,coordinates:"integer half-open rectangles in bottom-left PDF page space; top-row-first raster conversion",color:"literal opaque RGB; exact alpha255",sameDocumentPageOrder:[0,1],pages},null,2)+"\n";
 const cs=template.replace("__PDF_B64__",B64(pdf)).replace("__ORACLE_B64__",B64(oracle)).replace("__PDF_HASH__",H(pdf)).replace("__ORACLE_HASH__",H(oracle));
 const manifest=JSON.stringify({schema:1,id,slug,file:"original.pdf",sha256:H(pdf),pages:[0,1],dpis:[72,144],width:292,height:120,sameDocument:true,annotations:false,status:"prepared; no runtime qualification"},null,2)+"\n";
 const models=JSON.stringify({schema:1,id,status:"analytic models only; measured capture evidence pending",models:[
 {name:"second-page-font-image-omitted",affectedPage:1,affectedRegions:pages[1].regions.filter(r=>/^glyph-[0-2]-[01]$/.test(r.name)).map(r=>r.name),expectedWrongVisits72:216,expectedWrongVisits144:864,wrongRGB:[255,0,255],basis:"The unpainted glyph tile leaves magenta underpaint; none of the six literal image colors is magenta."},
 {name:"image-row-order-inverted",affectedPages:[0,1],basis:"All three top colors differ from their corresponding bottom colors. Each glyph panel has six6x6 guards.",expectedWrongVisitsPerPage72:216,expectedWrongVisitsPerPage144:864},
 {name:"second-page-uses-first-page-placement",affectedPage:1,basis:"Second-page glyph origin changes from20,40 to32,56; the literal page1 grid guards and blue identity marker cannot be satisfied by page0 content."}
 ],noNegativePdfGenerated:true,scope:"Models are discriminators, not production outcomes."},null,2)+"\n";
 return {"original.pdf":pdf,"oracle.json":oracle,"Type3SharedImageResourceTests.cs":cs,"manifest.json":manifest,"model-proof.json":models};
};
const expected={
  "original.pdf": "979c626ae850557095b71df84086805fd66a449c066b1b7dde181a2c517123fc",
  "oracle.json": "51f4d6e9dad5d267acda9bf4703708849cbfb7d9d19c548a87a5c2d898d92dd1",
  "Type3SharedImageResourceTests.cs": "a057d4adedb0989f7e721ea661899055a917c7af90ea49127b70e9645505de52",
  "manifest.json": "90aaba22542037035a7a959df3892964fa042acfdbd93d0e2d4737386d2bd734",
  "model-proof.json": "214b13e2a38f5574ecdadc07387df92e4cd589755b1a3d30edfb13527f9be91c"
};
const sha=s=>crypto.createHash("sha256").update(s,"utf8").digest("hex");
const b64=s=>Buffer.from(s,"utf8").toString("base64");
const files=build(fs.readFileSync(path.join(root,"author-template.cs.txt"),"utf8"),sha,b64);
fs.mkdirSync(output,{recursive:true});
for(const [name,content] of Object.entries(files)){
 if(sha(content)!==expected[name])throw Error("Golden authored byte mismatch: "+name);
 fs.writeFileSync(path.join(output,name),content,"utf8");
}
console.log(JSON.stringify({generated:Object.entries(files).map(([name,s])=>({name,bytes:Buffer.byteLength(s),sha256:sha(s)}))},null,2));
