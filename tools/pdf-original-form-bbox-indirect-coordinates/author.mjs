// SPDX-License-Identifier: MIT
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import {fileURLToPath} from "node:url";
const root=path.dirname(fileURLToPath(import.meta.url));
const target=path.resolve(process.argv[2]??root);
const H=s=>crypto.createHash("sha256").update(s,"utf8").digest("hex");
const B64=s=>Buffer.from(s,"utf8").toString("base64");
const generate=function generate199(template,H,B64){
 const id="ISO-FORM-BBOX-INDIRECT-COORDINATES-01",slug="form-bbox-indirect-coordinates",width=384,height=128,black=[0,0,0],white=[255,255,255];
 const panels=[{x:16,y:24,kind:"direct"},{x:144,y:24,kind:"indirect-coordinates"},{x:272,y:24,kind:"flat"}],r=(x,y,w,h)=>`${x} ${y} ${w} ${h} re`;
 const commands=["1 g 0 0 384 128 re f"];for(let i=0;i<panels.length;i++){const p=panels[i];commands.push(`q 1 0 0 1 ${p.x} ${p.y} cm`);if(i<2)commands.push(`/F${i} Do`);else commands.push("0 g 8 12 36 24 re f");commands.push("0 g 64 8 12 12 re f","Q");}commands.push("0 g 368 112 8 8 re f");
 const body=commands.join("\n")+"\n",paint="0 g 0 0 64 64 re f\n",stream=(s,e="")=>`<< ${e} /Length ${s.length} >>\nstream\n${s}endstream`;
 const objs=["<< /Type /Catalog /Pages 2 0 R >>","<< /Type /Pages /Kids [3 0 R] /Count 1 >>",`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${width} ${height}] /CropBox [0 0 ${width} ${height}] /Resources << /XObject << /F0 5 0 R /F1 6 0 R >> >> /Contents 4 0 R >>`,stream(body),stream(paint,"/Type /XObject /Subtype /Form /FormType 1 /BBox [8 12 44 36] /Resources << >>"),stream(paint,"/Type /XObject /Subtype /Form /FormType 1 /BBox [7 0 R 8 0 R 9 0 R 10 0 R] /Resources << >>"),"8","12","44","36"];
 let pdf="%PDF-1.7\n% Original MIT Form BBox indirect numeric coordinates\n",off=[0];for(let i=0;i<objs.length;i++){off.push(pdf.length);pdf+=`${i+1} 0 obj\n${objs[i]}\nendobj\n`;}let sx=pdf.length;pdf+=`xref\n0 ${objs.length+1}\n0000000000 65535 f \n`+off.slice(1).map(n=>`${String(n).padStart(10,"0")} 00000 n \n`).join("")+`trailer\n<< /Size ${objs.length+1} /Root 1 0 R >>\nstartxref\n${sx}\n%%EOF\n`;
 const probes=[["centre",[16,20,16,8]],["lower-inside",[16,14,16,4]],["upper-inside",[16,30,16,4]],["left-inside",[10,20,4,8]],["right-inside",[38,20,4,8]],["left-outside",[2,20,4,8]],["right-outside",[46,20,8,8]],["below",[16,4,16,4]],["above",[16,40,16,8]],["far-form-paint",[56,48,4,8]],["caller-marker",[66,10,8,8]],["caller-paper",[80,10,8,8]]];
 const inside=(x,y,a,b,c,d)=>x>=a&&x<c&&y>=b&&y<d;
 const boxes={correct:[8,12,44,36],"ignore-bbox":[0,0,64,64],"zero-unresolved-coordinates":[0,0,0,0],"lower-left-x-unresolved":[0,12,44,36],"coordinate-order-swapped":[12,8,36,44]};
 const color=(p,x,y,model="correct")=>{const b=p.kind==="indirect-coordinates"?boxes[model]:boxes.correct;return inside(x,y,64,8,76,20)||inside(x,y,0,0,64,64)&&inside(x,y,...b)?black:white;};
 const regions=[];for(let i=0;i<panels.length;i++){const p=panels[i];for(const[name,q]of probes)regions.push({id:`panel-${i}-${p.kind}/${name}`,rect:[p.x+q[0],p.y+q[1],q[2],q[3]],rgb:color(p,q[0]+q[2]/2,q[1]+q[3]/2)});}
 regions.push({id:"following-page-black",rect:[370,114,4,4],rgb:black},{id:"following-page-white",rect:[358,114,4,4],rgb:white});const visits=regions.reduce((n,q)=>n+q.rect[2]*q.rect[3],0);
 const o={schema:1,id,width,height,coordinate_system:"PDF bottom-left; exact opaque black/white interiors, away from boundaries",clauses:["7.3.6","7.3.10","8.10.1","8.10.2/Table95"],contract:"Four indirect numeric elements of a normal Form BBox resolve to [8 12 44 36] and clip to the same asymmetric 36x24 rectangle as direct numbers and independent flat paths. Caller and page witnesses are controls; no new generic rectangle or restoration credit.",panels,bbox:[8,12,44,36],regions,visits_at_72:visits,scope:"Form BBox numeric coordinates only; distinct from Form Matrix coefficients, page-box coordinates, whole-array indirection and transform/bounds geometry already covered."};
 const models=Object.keys(boxes).filter(x=>x!=="correct").map(model=>({model,bbox_prediction:boxes[model],rows:[72,144].map(dpi=>{const s=dpi/72;let wrong=0,guards=[];for(let i=0;i<panels.length;i++)for(let j=0;j<probes.length;j++){const p=panels[i],q=probes[j][1],ref=regions[i*probes.length+j];let n=0;for(let y=q[1]*s;y<(q[1]+q[3])*s;y++)for(let x=q[0]*s;x<(q[0]+q[2])*s;x++)if(color(p,(x+.5)/s,(y+.5)/s,model).join()!==ref.rgb.join())n++;if(n)guards.push({id:ref.id,wrong:n});wrong+=n;}if(!wrong)throw Error(model);return{dpi,wrong,guards};})}));
 const proof={schema:1,id,kind:"Analytic wrong-result predictions, not generated counterexample PDFs or execution results",models,minimum_correct_boundary_clearance_points:2,no_duplicate_credit_for:["direct and whole-array object indirection","page-box coordinate references","Form Matrix coefficient references","Form clip geometry and restoration controls"]};
 const ot=JSON.stringify(o,null,2)+"\n";let cs=template.replaceAll("CalculatorTrigDegreeTintTests","FormBBoxIndirectCoordinatesTests").replaceAll("TrigDegreeTintsMatchFlatEndpointControls","IndirectBBoxCoordinatesMatchDirectAndFlatClipping").replaceAll("calculator-trig-degree-tint",slug).replaceAll("7.10.5","8.10.2").replace("and8.6.6.4: degree-valued sin/cos control ordinary tint painting.","and 7.3.10: numeric Form BBox references resolve before clipping.").replace("256 * scale","128 * scale").replace("int expectedVisits = 9732;","int expectedVisits = "+visits+";");
 cs=cs.replace('private const string Pdf = "";','private const string Pdf = "'+B64(pdf)+'";').replace('private const string Oracle = "";','private const string Oracle = "'+B64(ot)+'";').replace(/byte\[\] pdf = Decode\(Pdf, "[a-f0-9]+"\);/,'byte[] pdf = Decode(Pdf, "'+H(pdf)+'");').replace(/byte\[\] oracleBytes = Decode\(Oracle, "[a-f0-9]+"\);/,'byte[] oracleBytes = Decode(Oracle, "'+H(ot)+'");');
 return{"original.pdf":pdf,"oracle.json":ot,"FormBBoxIndirectCoordinatesTests.cs":cs,"model-proof.json":JSON.stringify(proof,null,2)+"\n"};
};
const files=generate(fs.readFileSync(path.join(root,"author-template.cs.txt"),"utf8"),H,B64);
fs.mkdirSync(target,{recursive:true});
for(const [name,text] of Object.entries(files)){fs.writeFileSync(path.join(target,name),text);console.log(JSON.stringify({name,bytes:Buffer.byteLength(text),sha256:H(text)}));}
