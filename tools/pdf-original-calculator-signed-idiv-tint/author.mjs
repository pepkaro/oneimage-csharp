// SPDX-License-Identifier: MIT
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
const build=function build(template,H,B){
 const W=384,HT=240,id="ISO-CALCULATOR-SIGNED-IDIV-TINT-01",slug="calculator-signed-idiv-tint";
 const rows=[
 {id:"negative-dividend",a:-2,b:3,offset:1,expected:1,program:"{ pop -2 3 idiv 1 add }"},
 {id:"negative-divisor",a:2,b:-3,offset:1,expected:1,program:"{ pop 2 -3 idiv 1 add }"},
 {id:"both-negative",a:-7,b:-2,offset:-3,expected:0,program:"{ pop -7 -2 idiv 3 sub }"},
 {id:"both-positive",a:7,b:2,offset:-3,expected:0,program:"{ pop 7 2 idiv 3 sub }"}];
 const xs=[16,144,272],ys=[176,128,80,32],panels=["subject","type2","flat"],regions=[],commands=[],rects=[];
 const paint=(x,y,w,h,rgb)=>rects.push({rect:[x,y,w,h],rgb});
 const addReg=(name,rect,rgb,panel,row,role)=>regions.push({name,rect,rgb,panel,row,role});
 for(let j=0;j<4;j++)for(let k=0;k<3;k++){
  const row=rows[j],x=xs[k],y=ys[j],panel=panels[k],value=row.expected?255:0;
  commands.push(`0 1 0 rg ${x-4} ${y-4} 104 40 re f 1 g ${x} ${y} 96 32 re f`);
  paint(x-4,y-4,104,40,[0,255,0]);paint(x,y,96,32,[255,255,255]);
  if(k===0)commands.push(`/S${j} cs 1 scn ${x} ${y} 96 32 re f`);
  if(k===1)commands.push(`/${row.expected?"White":"Black"} cs 0.25 scn ${x} ${y} 96 32 re f`);
  if(k===2)commands.push(`${row.expected} g ${x} ${y} 96 32 re f`);
  paint(x,y,96,32,[value,value,value]);
  addReg(`${row.id}/${panel}/interior`,[x+4,y+4,88,24],[value,value,value],panel,j,"interior");
  addReg(`${row.id}/${panel}/left-frame`,[x-3,y+4,2,24],[0,255,0],panel,j,"frame");
  addReg(`${row.id}/${panel}/top-frame`,[x+4,y+33,88,2],[0,255,0],panel,j,"frame");
  addReg(`${row.id}/${panel}/gap`,[x+102,y+8,4,8],[255,255,255],panel,j,"gap");
 }
 commands.push("0 g 368 224 8 8 re f");paint(368,224,8,8,[0,0,0]);
 addReg("page/lower-left",[4,4,4,4],[255,255,255],"page",-1,"guard");
 addReg("page/lower-right",[376,4,4,4],[255,255,255],"page",-1,"guard");
 addReg("page/upper-left",[4,224,4,8],[255,255,255],"page",-1,"guard");
 addReg("page/following-black",[370,226,4,4],[0,0,0],"page",-1,"guard");
 const at=(x,y)=>{let c=[255,255,255];for(const r of rects){const[a,b,w,h]=r.rect;if(x>=a&&x<a+w&&y>=b&&y<b+h)c=r.rgb;}return c;};
 let visits=0;
 for(const r of regions){const[x,y,w,h]=r.rect;if(![x,y,w,h].every(Number.isInteger)||x<0||y<0||x+w>W||y+h>HT)throw Error("bounds");
 for(let yy=y;yy<y+h;yy++)for(let xx=x;xx<x+w;xx++){if(at(xx+.5,yy+.5).join()!==r.rgb.join())throw Error("analytic overlap "+r.name);visits++;}}
 const modelRows={floor_quotient:[0,1],ceiling_quotient:[2,3],nearest_integer_quotient:[0,1,2,3]};
 const models={};
 for(const[n,rr]of Object.entries(modelRows)){let wrong=0;const override={};for(const r of regions)if(r.panel==="subject"&&r.role==="interior"&&rr.includes(r.row)){override[r.name]=r.rgb[0]===0?[255,255,255]:[0,0,0];wrong+=r.rect[2]*r.rect[3];}models[n]={wrong72:wrong,wrong144:wrong*4,overrides:override};if(!wrong)throw Error("model not discriminating");}
 const oracle=JSON.stringify({schema:1,id,width:W,height:HT,coordinate_system:"integer half-open PDF bottom-left rectangles; captures top-row-first",color:"exact opaque black/white/green interiors; no antialiased-edge scoring",annotations:false,rows,models,visits72:visits,visits144:visits*4,regions},null,2)+"\n";
 const stream=(code,extra="")=>`<< /Length ${code.length} ${extra} >>\nstream\n${code}\nendstream`;
 const csResources=rows.map((r,i)=>`/S${i} [/Separation /AuthoredSignedIdiv${i} /DeviceGray ${i+5} 0 R]`).join("\n")+`\n/White [/Separation /AuthoredWhite /DeviceGray << /FunctionType 2 /Domain [0 1] /C0 [1] /C1 [1] /N 1 /Range [0 1] >>]\n/Black [/Separation /AuthoredBlack /DeviceGray << /FunctionType 2 /Domain [0 1] /C0 [0] /C1 [0] /N 1 /Range [0 1] >>]`;
 const content=commands.join("\n")+"\n";
 const objs=["<< /Type /Catalog /Pages 2 0 R >>","<< /Type /Pages /Count 1 /Kids [3 0 R] >>",`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${W} ${HT}] /CropBox [0 0 ${W} ${HT}] /Resources << /ColorSpace << ${csResources} >> >> /Contents 4 0 R >>`,stream(content),...rows.map(r=>stream(r.program,"/FunctionType 4 /Domain [0 1] /Range [0 1]"))];
 let pdf="%PDF-1.7\n% Original MIT bounded integer-quotient tint rendering\n",offsets=[];
 for(let i=0;i<objs.length;i++){offsets.push(pdf.length);pdf+=`${i+1} 0 obj\n${objs[i]}\nendobj\n`;}
 const xref=pdf.length;
 pdf+=`xref\n0 ${objs.length+1}\n0000000000 65535 f \n`+offsets.map(n=>String(n).padStart(10,"0")+" 00000 n \n").join("")+`trailer\n<< /Size ${objs.length+1} /Root 1 0 R >>\nstartxref\n${xref}\n%%EOF\n`;
 if([...pdf].some(c=>c.charCodeAt(0)>127))throw Error("not ASCII");
 for(let i=0;i<offsets.length;i++)if(!pdf.slice(offsets[i]).startsWith(`${i+1} 0 obj\n`))throw Error("xref");
 if(pdf.split(/stream\n/).length<2)throw Error("streams");
 for(const row of rows){const q=Math.trunc(row.a/row.b);if(q+row.offset!==row.expected||row.b===0||![row.a,row.b].every(Number.isInteger))throw Error("semantic proof");}
 const code=template.replace("@@PDF@@",B(pdf)).replace("@@ORACLE@@",B(oracle)).replace("@@PDF_HASH@@",H(pdf)).replace("@@ORACLE_HASH@@",H(oracle)).replace("@@VISITS@@",String(visits));
 if(code.includes("@@"))throw Error("unresolved template");
 const proof=JSON.stringify({status:"hosted pure authoring/analytic checks only; no Node/native/PDF decoder/reference/compiler/product execution",structure:{objects:objs.length,xref_entries:objs.length+1,offsets,startxref:xref,ascii:true,stream_lengths:[content.length,...rows.map(r=>r.program.length)]},rows:rows.map(r=>({id:r.id,integer_operands:[r.a,r.b],quotient:Math.trunc(r.a/r.b),literal_output:r.expected,stack_peak:2,stack_final:1,domain:[0,1],range:[0,1]})),geometry:{region_count:regions.length,visits72:visits,visits144:visits*4,independent_flat_point_analysis:true},models:Object.fromEntries(Object.entries(models).map(([n,v])=>[n,{wrong72:v.wrong72,wrong144:v.wrong144}]))},null,2)+"\n";
 return {"original.pdf":pdf,"oracle.json":oracle,"CalculatorSignedIdivTintTests.cs":code,"manifest.json":JSON.stringify({schema:1,cases:[{id:slug,file:"original.pdf",sha256:H(pdf),page:0,dpis:[72,144],width:W,height:HT,annotations:false,user_unit:1}],status:"prepared only"},null,2)+"\n","model-proof.json":proof};
};
const sha=s=>crypto.createHash("sha256").update(s,"utf8").digest("hex");
const b64=s=>Buffer.from(s,"utf8").toString("base64");
const template=Buffer.from("Ly8gU1BEWC1MaWNlbnNlLUlkZW50aWZpZXI6IE1JVAp1c2luZyBTeXN0ZW07CnVzaW5nIFN5c3RlbS5JTzsKdXNpbmcgU3lzdGVtLlNlY3VyaXR5LkNyeXB0b2dyYXBoeTsKdXNpbmcgU3lzdGVtLlRleHQuSnNvbjsKdXNpbmcgT25lSW1hZ2U7CnVzaW5nIE9uZUltYWdlLlBkZjsKdXNpbmcgWHVuaXQ7CgpuYW1lc3BhY2UgT25lSW1hZ2UuUGRmLlRlc3RzOwoKLy8gSVNPMzIwMDAtMToyMDA4IDcuMTAuNS9UYWJsZTQyIGFuZDguNi42LjQ7IFBMUk0zIGlkaXYsIHByaW50ZWRwNjA1LgovLyBWYWxpZCBzaWduZWQgaW50ZWdlciBkaXZpc2lvbiBkaXNjYXJkcyB0aGUgZnJhY3Rpb25hbCBxdW90aWVudCBiZWZvcmUgdGludCBwYWludGluZy4KLy8gT3JpZ2luYWwgTUlUIHByZWZsaWdodCBvbmx5OiBjb21waWxhdGlvbiBhbmQgYWxsIHJlZmVyZW5jZS9wcm9kdWN0IGV4ZWN1dGlvbiBwZW5kaW5nLgpwdWJsaWMgc2VhbGVkIGNsYXNzIENhbGN1bGF0b3JTaWduZWRJZGl2VGludFRlc3RzCnsKICAgIHByaXZhdGUgY29uc3Qgc3RyaW5nIFBkZiA9ICJAQFBERkBAIjsKICAgIHByaXZhdGUgY29uc3Qgc3RyaW5nIE9yYWNsZSA9ICJAQE9SQUNMRUBAIjsKCiAgICBbVGhlb3J5XQogICAgW0lubGluZURhdGEoNzIpXQogICAgW0lubGluZURhdGEoMTQ0KV0KICAgIFtUcmFpdCgiU2VjdGlvbiIsICI3LjEwLjUiKV0KICAgIHB1YmxpYyB2b2lkIFNpZ25lZEludGVnZXJRdW90aWVudHNSZWFjaFRpbnRQYWludGluZ1dpdGhvdXRGbG9vcmluZyhpbnQgZHBpKQogICAgewogICAgICAgIGJ5dGVbXSBwZGYgPSBEZWNvZGUoUGRmLCAiQEBQREZfSEFTSEBAIik7CiAgICAgICAgYnl0ZVtdIG9yYWNsZUJ5dGVzID0gRGVjb2RlKE9yYWNsZSwgIkBAT1JBQ0xFX0hBU0hAQCIpOwogICAgICAgIHVzaW5nIEpzb25Eb2N1bWVudCBvcmFjbGUgPSBKc29uRG9jdW1lbnQuUGFyc2Uob3JhY2xlQnl0ZXMpOwogICAgICAgIGludCBzY2FsZSA9IGRwaSAvIDcyOwogICAgICAgIHZhciBvcHRpb25zID0gbmV3IFBkZlJlbmRlck9wdGlvbnMKICAgICAgICB7CiAgICAgICAgICAgIERwaSA9IGRwaSwgRmlyc3RQYWdlID0gMCwgUGFnZUNvdW50ID0gMSwgQm94ID0gUGRmUGFnZUJveC5Dcm9wQm94LAogICAgICAgICAgICBBbm5vdGF0aW9ucyA9IFBkZkFubm90YXRpb25SZW5kZXJpbmcuTm9uZSwKICAgICAgICAgICAgQmFja2dyb3VuZCA9IG5ldyBSZ2JhMzIoMjU1LCAyNTUsIDI1NSwgMjU1KQogICAgICAgIH07CiAgICAgICAgdmFyIGNvbmZpZ3VyYXRpb24gPSBuZXcgSW1hZ2VDb25maWd1cmF0aW9uKCkuQWRkKG5ldyBQZGZGb3JtYXQob3B0aW9ucykpOwogICAgICAgIEltYWdlIGltYWdlID0gSW1hZ2UuTG9hZChwZGYsIG5ldyBMb2FkT3B0aW9ucyB7IENvbmZpZ3VyYXRpb24gPSBjb25maWd1cmF0aW9uIH0sIFRlc3RDb250ZXh0LkN1cnJlbnQuQ2FuY2VsbGF0aW9uVG9rZW4pOwogICAgICAgIEFzc2VydC5FcXVhbCgzODQgKiBzY2FsZSwgaW1hZ2UuV2lkdGgpOwogICAgICAgIEFzc2VydC5FcXVhbCgyNDAgKiBzY2FsZSwgaW1hZ2UuSGVpZ2h0KTsKICAgICAgICBSZ2JhMzJbXSBwaXhlbHMgPSBpbWFnZS5Ub0FycmF5PFJnYmEzMj4obWF4RGVncmVlOiAxLCBjYW5jZWxsYXRpb25Ub2tlbjogVGVzdENvbnRleHQuQ3VycmVudC5DYW5jZWxsYXRpb25Ub2tlbik7CiAgICAgICAgaW50IHZpc2l0cyA9IDAsIHdyb25nID0gMDsKICAgICAgICBmb3JlYWNoIChKc29uRWxlbWVudCBwIGluIG9yYWNsZS5Sb290RWxlbWVudC5HZXRQcm9wZXJ0eSgicmVnaW9ucyIpLkVudW1lcmF0ZUFycmF5KCkpCiAgICAgICAgewogICAgICAgICAgICBKc29uRWxlbWVudCByID0gcC5HZXRQcm9wZXJ0eSgicmVjdCIpLCByZ2IgPSBwLkdldFByb3BlcnR5KCJyZ2IiKTsKICAgICAgICAgICAgZm9yIChpbnQgeSA9IHJbMV0uR2V0SW50MzIoKSAqIHNjYWxlOyB5IDwgKHJbMV0uR2V0SW50MzIoKSArIHJbM10uR2V0SW50MzIoKSkgKiBzY2FsZTsgeSsrKQogICAgICAgICAgICBmb3IgKGludCB4ID0gclswXS5HZXRJbnQzMigpICogc2NhbGU7IHggPCAoclswXS5HZXRJbnQzMigpICsgclsyXS5HZXRJbnQzMigpKSAqIHNjYWxlOyB4KyspCiAgICAgICAgICAgIHsKICAgICAgICAgICAgICAgIFJnYmEzMiB2ID0gcGl4ZWxzWygoaW1hZ2UuSGVpZ2h0IC0gMSAtIHkpICogaW1hZ2UuV2lkdGgpICsgeF07CiAgICAgICAgICAgICAgICB2aXNpdHMrKzsKICAgICAgICAgICAgICAgIGlmICh2LlIgIT0gcmdiWzBdLkdldEJ5dGUoKSB8fCB2LkcgIT0gcmdiWzFdLkdldEJ5dGUoKSB8fCB2LkIgIT0gcmdiWzJdLkdldEJ5dGUoKSB8fCB2LkEgIT0gMjU1KSB3cm9uZysrOwogICAgICAgICAgICB9CiAgICAgICAgfQogICAgICAgIEFzc2VydC5FcXVhbChAQFZJU0lUU0BAICogc2NhbGUgKiBzY2FsZSwgdmlzaXRzKTsKICAgICAgICBUZXN0Q29udGV4dC5DdXJyZW50LlRlc3RPdXRwdXRIZWxwZXIhLldyaXRlTGluZSgkImRwaT17ZHBpfSBzYW1wbGVzPXt2aXNpdHN9IHdyb25nPXt3cm9uZ30iKTsKICAgICAgICBDYXB0dXJlKHBpeGVscywgaW1hZ2UuV2lkdGgsIGltYWdlLkhlaWdodCwgZHBpKTsKICAgICAgICBBc3NlcnQuRXF1YWwoMCwgd3JvbmcpOwogICAgfQoKICAgIHByaXZhdGUgc3RhdGljIGJ5dGVbXSBEZWNvZGUoc3RyaW5nIHZhbHVlLCBzdHJpbmcgZXhwZWN0ZWQpCiAgICB7CiAgICAgICAgYnl0ZVtdIGIgPSBDb252ZXJ0LkZyb21CYXNlNjRTdHJpbmcodmFsdWUpOwogICAgICAgIEFzc2VydC5FcXVhbChleHBlY3RlZCwgQ29udmVydC5Ub0hleFN0cmluZ0xvd2VyKFNIQTI1Ni5IYXNoRGF0YShiKSkpOwogICAgICAgIHJldHVybiBiOwogICAgfQoKICAgIHByaXZhdGUgc3RhdGljIHZvaWQgQ2FwdHVyZShSZ2JhMzJbXSBwaXhlbHMsIGludCB3aWR0aCwgaW50IGhlaWdodCwgaW50IGRwaSkKICAgIHsKICAgICAgICBzdHJpbmc/IGZvbGRlciA9IEVudmlyb25tZW50LkdldEVudmlyb25tZW50VmFyaWFibGUoIk9SSUdJTkFMX1BERl9DQVNFX0NBUFRVUkVfRElSIik7CiAgICAgICAgaWYgKHN0cmluZy5Jc051bGxPcldoaXRlU3BhY2UoZm9sZGVyKSkgcmV0dXJuOwogICAgICAgIERpcmVjdG9yeS5DcmVhdGVEaXJlY3RvcnkoZm9sZGVyKTsKICAgICAgICBieXRlW10gcmdiYSA9IG5ldyBieXRlW3BpeGVscy5MZW5ndGggKiA0XTsKICAgICAgICBmb3IgKGludCBpID0gMDsgaSA8IHBpeGVscy5MZW5ndGg7IGkrKykKICAgICAgICB7CiAgICAgICAgICAgIHJnYmFbaSAqIDRdID0gcGl4ZWxzW2ldLlI7IHJnYmFbKGkgKiA0KSArIDFdID0gcGl4ZWxzW2ldLkc7CiAgICAgICAgICAgIHJnYmFbKGkgKiA0KSArIDJdID0gcGl4ZWxzW2ldLkI7IHJnYmFbKGkgKiA0KSArIDNdID0gcGl4ZWxzW2ldLkE7CiAgICAgICAgfQogICAgICAgIHN0cmluZyBuYW1lID0gImNhbGN1bGF0b3Itc2lnbmVkLWlkaXYtdGludC0iICsgZHBpLlRvU3RyaW5nKFN5c3RlbS5HbG9iYWxpemF0aW9uLkN1bHR1cmVJbmZvLkludmFyaWFudEN1bHR1cmUpOwogICAgICAgIEZpbGUuV3JpdGVBbGxCeXRlcyhQYXRoLkNvbWJpbmUoZm9sZGVyLCBuYW1lICsgIi5yZ2JhIiksIHJnYmEpOwogICAgICAgIEZpbGUuV3JpdGVBbGxUZXh0KFBhdGguQ29tYmluZShmb2xkZXIsIG5hbWUgKyAiLmpzb24iKSwgSnNvblNlcmlhbGl6ZXIuU2VyaWFsaXplKG5ldwogICAgICAgIHsKICAgICAgICAgICAgd2lkdGgsIGhlaWdodCwgZHBpLCBmb3JtYXQgPSAiUkdCQTgiLAogICAgICAgICAgICBzaGEyNTYgPSBDb252ZXJ0LlRvSGV4U3RyaW5nTG93ZXIoU0hBMjU2Lkhhc2hEYXRhKHJnYmEpKQogICAgICAgIH0pKTsKICAgIH0KfQo=","base64").toString("utf8");
const expected={"original.pdf":{"bytes":2526,"sha256":"2fb072bf30de500bf4c0f7831ea86e2b9f78002607aaec8b7b1d3e145fc0ba19"},"oracle.json":{"bytes":15324,"sha256":"27a31328c2369a218f8a9a2631f0c5d254c2638081bd549da524bfe3e019ee93"},"CalculatorSignedIdivTintTests.cs":{"bytes":27700,"sha256":"42ca4af3c998c76f9f4237a7777a827f01582507fb88717ca5a8876d1d30860c"},"manifest.json":{"bytes":390,"sha256":"927a218dba5302e01e8ce057bbf175f540f78560cbbe60d9b4ba83e1b4e5fc44"},"model-proof.json":{"bytes":2009,"sha256":"69182a5fc8e7b2b753cb7b223e5ece897ca57ec9c124b9911073991678c554ff"}};
const outputs=build(template,sha,b64);
const out=path.resolve(process.argv[2]||"replay");fs.mkdirSync(out,{recursive:true});
for(const[n,s]of Object.entries(outputs)){if(Buffer.byteLength(s,"utf8")!==expected[n].bytes||sha(s)!==expected[n].sha256)throw Error("Golden mismatch "+n);fs.writeFileSync(path.join(out,n),s);}
console.log(JSON.stringify({golden_files_verified:Object.keys(outputs).length,files:expected}));
