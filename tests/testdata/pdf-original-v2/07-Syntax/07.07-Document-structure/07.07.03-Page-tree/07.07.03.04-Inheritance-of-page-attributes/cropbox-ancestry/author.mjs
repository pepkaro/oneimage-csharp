// SPDX-License-Identifier: MIT
// Original CropBox ancestry fixture authoring and analytic controls.
// The authoring core ran in V8; this Node file-output wrapper has not run.
import { writeFileSync, mkdirSync } from "node:fs";
import { resolve } from "node:path";
const outputDirectory=resolve(process.argv[2]??".");
const collected=new Map();
const store=(key,value)=>collected.set(key,value);
const text=value=>console.log(JSON.stringify(value));

function utf8(s){const a=[];for(const ch of s){let c=ch.codePointAt(0);if(c<128)a.push(c);else if(c<2048)a.push(192|(c>>6),128|(c&63));else if(c<65536)a.push(224|(c>>12),128|((c>>6)&63),128|(c&63));else a.push(240|(c>>18),128|((c>>12)&63),128|((c>>6)&63),128|(c&63));}return new Uint8Array(a);}
function b64decode(s){const chars="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",a=[];let b=0,bits=0;for(const c of s){if(c==="=")break;const v=chars.indexOf(c);if(v<0){if(/\s/.test(c))continue;throw Error("bad base64");}b=(b<<6)|v;bits+=6;if(bits>=8){bits-=8;a.push((b>>bits)&255);}}return new Uint8Array(a);}
function sha256(bytes){const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2],H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19];const n=Math.ceil((bytes.length+9)/64)*64,p=new Uint8Array(n);p.set(bytes);p[bytes.length]=128;let bits=bytes.length*8;for(let i=0;i<8;i++){p[n-1-i]=bits%256;bits=Math.floor(bits/256);}const ro=(x,n)=>(x>>>n)|(x<<(32-n));for(let off=0;off<n;off+=64){const w=new Uint32Array(64);for(let i=0;i<16;i++)w[i]=((p[off+4*i]<<24)|(p[off+4*i+1]<<16)|(p[off+4*i+2]<<8)|p[off+4*i+3])>>>0;for(let i=16;i<64;i++){const x=w[i-15],y=w[i-2];w[i]=(w[i-16]+(ro(x,7)^ro(x,18)^(x>>>3))+w[i-7]+(ro(y,17)^ro(y,19)^(y>>>10)))>>>0;}let [a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const t1=(h+(ro(e,6)^ro(e,11)^ro(e,25))+((e&f)^(~e&g))+K[i]+w[i])>>>0,t2=((ro(a,2)^ro(a,13)^ro(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}for(const [i,v]of [a,b,c,d,e,f,g,h].entries())H[i]=(H[i]+v)>>>0;}return H.map(x=>x.toString(16).padStart(8,"0")).join("");}
function sha1(bytes){const n=Math.ceil((bytes.length+9)/64)*64,p=new Uint8Array(n);p.set(bytes);p[bytes.length]=128;let bits=bytes.length*8;for(let i=0;i<8;i++){p[n-1-i]=bits%256;bits=Math.floor(bits/256);}const H=[0x67452301,0xefcdab89,0x98badcfe,0x10325476,0xc3d2e1f0],rot=(x,n)=>(x<<n)|(x>>>(32-n));for(let off=0;off<n;off+=64){const w=new Uint32Array(80);for(let i=0;i<16;i++)w[i]=((p[off+4*i]<<24)|(p[off+4*i+1]<<16)|(p[off+4*i+2]<<8)|p[off+4*i+3])>>>0;for(let i=16;i<80;i++)w[i]=rot(w[i-3]^w[i-8]^w[i-14]^w[i-16],1)>>>0;let[a,b,c,d,e]=H;for(let i=0;i<80;i++){let f,k;if(i<20){f=(b&c)|(~b&d);k=0x5a827999;}else if(i<40){f=b^c^d;k=0x6ed9eba1;}else if(i<60){f=(b&c)|(b&d)|(c&d);k=0x8f1bbcdc;}else{f=b^c^d;k=0xca62c1d6;}const t=(rot(a,5)+f+e+k+w[i])>>>0;e=d;d=c;c=rot(b,30)>>>0;b=a;a=t;}for(const[i,v]of[a,b,c,d,e].entries())H[i]=(H[i]+v)>>>0;}return H.map(x=>x.toString(16).padStart(8,"0")).join("");}
function gitBlob(b){const h=utf8("blob "+b.length+"\0"),a=new Uint8Array(h.length+b.length);a.set(h);a.set(b,h.length);return sha1(a);}


const ROOT_BOX=[20,20,180,120],NEAR_BOX=[40,10,200,90],LEAF_BOX=[60,30,140,100];
const content="0 g\n72 56 16 12 re f\n24 24 8 8 re f\n184 16 8 8 re f\n124 94 8 4 re f\n";
const flat=[
 {crop:ROOT_BOX,size:[160,100],rects:[[52,36,16,12],[4,4,8,8],[104,74,8,4]]},
 {crop:NEAR_BOX,size:[160,80],rects:[[32,46,16,12],[144,6,8,8]]},
 {crop:LEAF_BOX,size:[80,70],rects:[[12,26,16,12],[64,64,8,4]]},
 {crop:ROOT_BOX,size:[160,100],rects:[[52,36,16,12],[4,4,8,8],[104,74,8,4]]}
];
const stream=s=>"<< /Length "+utf8(s).length+" >>\nstream\n"+s+"endstream";
function pdf(objects){let out="%PDF-1.7\n% Original MIT CropBox ancestry\n";const offsets=[];objects.forEach((obj,i)=>{offsets.push(utf8(out).length);out+=(i+1)+" 0 obj\n"+obj+"\nendobj\n";});const xref=utf8(out).length;out+="xref\n0 "+(objects.length+1)+"\n0000000000 65535 f \n";for(const n of offsets)out+=String(n).padStart(10,"0")+" 00000 n \n";out+="trailer\n<< /Size "+(objects.length+1)+" /Root 1 0 R >>\nstartxref\n"+xref+"\n%%EOF\n";return utf8(out);}
const subject=pdf([
 "<< /Type /Catalog /Pages 2 0 R >>",
 "<< /Type /Pages /Kids [3 0 R 4 0 R 7 0 R] /Count 4 /MediaBox [0 0 240 160] /CropBox [20 20 180 120] /Resources << >> >>",
 "<< /Type /Page /Parent 2 0 R /Contents 8 0 R >>",
 "<< /Type /Pages /Parent 2 0 R /Kids [5 0 R 6 0 R] /Count 2 /CropBox [40 10 200 90] >>",
 "<< /Type /Page /Parent 4 0 R /Contents 8 0 R >>",
 "<< /Type /Page /Parent 4 0 R /CropBox [60 30 140 100] /Contents 8 0 R >>",
 "<< /Type /Page /Parent 2 0 R /Contents 8 0 R >>",
 stream(content)
]);
const controlObjects=["<< /Type /Catalog /Pages 2 0 R >>","<< /Type /Pages /Kids [3 0 R 4 0 R 5 0 R 6 0 R] /Count 4 >>"];
flat.forEach((p,i)=>controlObjects.push("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 "+p.size.join(" ")+"] /Resources << >> /Contents "+(i+7)+" 0 R >>"));
flat.forEach(p=>controlObjects.push(stream("0 g\n"+p.rects.map(r=>r.join(" ")+" re f\n").join(""))));
const control=pdf(controlObjects);
function b64encode(bytes){const chars="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",out=[];for(let i=0;i<bytes.length;i+=3){const a=bytes[i],b=bytes[i+1]??0,c=bytes[i+2]??0,n=(a<<16)|(b<<8)|c;out.push(chars[(n>>>18)&63],chars[(n>>>12)&63],i+1<bytes.length?chars[(n>>>6)&63]:"=",i+2<bytes.length?chars[n&63]:"=");}return out.join("");}
function validate(bytes,objectCount,leafIds){const text=Array.from(bytes,b=>String.fromCharCode(b)).join("");if(!text.startsWith("%PDF-1.7\n"))throw Error("header");const m=/startxref\n(\d+)\n%%EOF\n$/.exec(text);if(!m)throw Error("trailer");const xo=Number(m[1]);if(text.slice(xo,xo+5)!=="xref\n")throw Error("xref offset");const lines=text.slice(xo).split("\n"),count=Number(lines[1].split(" ")[1]);if(count!==objectCount+1||lines[2]!=="0000000000 65535 f ")throw Error("xref count");const objects={};let streams=0;for(let id=1;id<=objectCount;id++){const off=Number(lines[id+2].slice(0,10));const prefix=id+" 0 obj\n";if(text.slice(off,off+prefix.length)!==prefix)throw Error("object offset "+id);const end=text.indexOf("\nendobj\n",off);if(end<0)throw Error("object end");const body=text.slice(off+prefix.length,end);objects[id]=body;const sm=/\/Length (\d+) >>\nstream\n/.exec(body);if(sm){const pos=sm.index+sm[0].length,endstream=body.indexOf("endstream",pos);if(utf8(body.slice(pos,endstream)).length!==Number(sm[1]))throw Error("stream length");streams++;}}
 for(const body of Object.values(objects))for(const ref of body.matchAll(/(\d+) 0 R/g))if(!objects[Number(ref[1])])throw Error("dangling ref");
 const seen=new Set(),found=[];function walk(id,parent){if(seen.has(id))throw Error("page cycle");seen.add(id);const body=objects[id];if(parent && !body.includes("/Parent "+parent+" 0 R"))throw Error("parent mismatch");if(/\/Type \/Pages\b/.test(body)){const kids=/\/Kids \[([^\]]+)\]/.exec(body);if(!kids)throw Error("kids");const n=found.length;for(const ref of kids[1].matchAll(/(\d+) 0 R/g))walk(Number(ref[1]),id);if(found.length-n!==Number(/\/Count (\d+)/.exec(body)[1]))throw Error("page count");}else if(/\/Type \/Page\b/.test(body))found.push(id);else throw Error("page type");}
 walk(2,0);if(JSON.stringify(found)!==JSON.stringify(leafIds))throw Error("page order");return {header:true,objectOffsets:objectCount,startxref:xo,streamLengths:streams,pageCount:found.length,pageOrder:found,danglingReferences:0,parentAndCountChecks:true,fullParserAcceptance:false};}
const checks={subject:validate(subject,8,[3,5,6,7]),control:validate(control,10,[3,4,5,6])};
const oracle={id:"ISO-CROPBOX-ANCESTRY-01",license:"MIT",frozenBeforeCaptures:true,status:"Source/oracle frozen; no renderer, OnePDF parser, product, compiler or CI execution",clauses:["ISO 32000-1:2008 7.7.3.3 Table 30 CropBox","ISO 32000-1:2008 7.7.3.4"],settings:{pageIndices:[0,1,2,3],dpis:[72,144],background:[255,255,255,255],annotations:"none",rotation:0,userUnit:1,pageBox:"CropBox with MediaBox fallback"},subjectMediaBox:[0,0,240,160],coordinateSystem:"PDF points; oracle rectangles left,bottom,width,height; PNG/RGBA rows top-down; scale=dpi/72",pages:flat.map((p,i)=>({page:i,case:["root inheritance before","nearest ancestor replaces root","leaf override replaces ancestor","root sibling after"][i],expectedSubjectCropBox:p.crop,expectedControlCropBox:[0,0,...p.size],expected72Dimensions:p.size,expected144Dimensions:p.size.map(x=>2*x),flatBlackRectangles:p.rects,regions:[
 ["common-marker",p.rects[0][0]+2,p.rects[0][1]+2,12,8,0],
 ...p.rects.slice(1).map((r,j)=>["secondary-"+j,r[0]+(r[3]===4?1:2),r[1]+(r[3]===4?1:2),r[2]-2*(r[3]===4?1:2),r[3]-2*(r[3]===4?1:2),0]),
 ["paper-upper-left",2,p.size[1]-6,4,4,255],
 ["paper-lower-right",p.size[0]-6,2,4,4,255],
 ["common-left-gap",p.rects[0][0]-6,p.rects[0][1]+3,3,4,255],
 ["common-right-gap",p.rects[0][0]+19,p.rects[0][1]+3,3,4,255],
 ["common-lower-gap",p.rects[0][0]+3,p.rects[0][1]-6,4,3,255],
 ["common-upper-gap",p.rects[0][0]+3,p.rects[0][1]+15,4,3,255]
 ]})),wrongModels:["omit-paint","paint-origin-shift-plus8x","use-root-box-for-every-page","intersect-all-ancestor-cropboxes","leak-leaf-box-to-root-sibling"],credits:{qualifiedFixtures:0,referenceCaptures:0,productRows:0,OnePdfSemanticRows:0,canonicalOrUpstreamCredit:0},authorship:"Wholly original vector rectangles, page hierarchy, normalized flat controls and numeric oracle authored for Robert L Pepka. No external fonts, artwork, upstream PDF inputs or private assets."};
const modelChecks=[];
for(const pg of oracle.pages){const [w,h]=pg.expected72Dimensions;for(const scale of [1,2]){function paintModel(mode){const W=w*scale,H=h*scale,a=new Uint8Array(W*H);a.fill(255);if(mode!=="omit-paint")for(const r of pg.flatBlackRectangles){const[ll,bb,rw,rh]=r,l=ll+(mode==="paint-origin-shift-plus8x"?8:0);for(let y=bb*scale;y<(bb+rh)*scale;y++)for(let x=l*scale;x<(l+rw)*scale;x++)if(x>=0&&x<W&&y>=0&&y<H)a[(H-1-y)*W+x]=0;}return a;}function score(a){let wrong=0,visits=0;for(const[name,l,b,rw,rh,g]of pg.regions){if(l<0||b<0||l+rw>w||b+rh>h)throw Error("probe outside");for(let y=b*scale;y<(b+rh)*scale;y++)for(let x=l*scale;x<(l+rw)*scale;x++){visits++;if(a[(h*scale-1-y)*w*scale+x]!==g)wrong++;}}return {wrong,visits};}
 for(const model of ["flat","omit-paint","paint-origin-shift-plus8x"]){const result=score(paintModel(model));if((model==="flat"&&result.wrong!==0)||(model!=="flat"&&result.wrong<=0))throw Error("nondiscriminating model");modelChecks.push({page:pg.page,dpi:scale*72,model,...result});}}
}
const dimensionalWrongModels=[
 {model:"use-root-box-for-every-page",wrongPages:[1,2],wrongSizes72:[[160,100],[160,100],[160,100],[160,100]]},
 {model:"intersect-all-ancestor-cropboxes",wrongPages:[1,2],wrongSizes72:[[160,100],[140,70],[80,60],[160,100]]},
 {model:"leak-leaf-box-to-root-sibling",wrongPages:[3],wrongSizes72:[[160,100],[160,80],[80,70],[80,70]]}
];
for(const m of dimensionalWrongModels)for(const page of m.wrongPages)if(JSON.stringify(m.wrongSizes72[page])===JSON.stringify(oracle.pages[page].expected72Dimensions))throw Error("wrong dimensions not discriminated");
const oracleText=JSON.stringify(oracle,null,2)+"\n";
const modelText=JSON.stringify({scope:"Analytic tool controls only; not PDF renderer evidence",pixelModels:modelChecks,dimensionModels:dimensionalWrongModels},null,2)+"\n";
const artifacts=[
 {name:"cropbox-ancestry.pdf",bytes:subject.length,sha256:sha256(subject),base64:b64encode(subject)},
 {name:"cropbox-flat-control.pdf",bytes:control.length,sha256:sha256(control),base64:b64encode(control)},
 {name:"oracle.json",bytes:utf8(oracleText).length,sha256:sha256(utf8(oracleText)),text:oracleText},
 {name:"oracle-model-checks.json",bytes:utf8(modelText).length,sha256:sha256(utf8(modelText)),text:modelText}
];
for(const a of artifacts.filter(a=>a.base64))if(sha256(b64decode(a.base64))!==a.sha256)throw Error("independent Base64 decode mismatch");
store("cropAncestryArtifacts",artifacts);store("cropAncestryOracle",oracle);store("cropAncestryStaticChecks",checks);store("cropAncestryModelChecks",{pixelModels:modelChecks,dimensionModels:dimensionalWrongModels});
text({artifacts:artifacts.map(a=>({name:a.name,bytes:a.bytes,sha256:a.sha256})),staticPdfChecks:checks,analyticControls:modelChecks.length,literalProbesPerPage:oracle.pages.map(p=>p.regions.length),visits72AcrossFourPages:modelChecks.filter(m=>m.model==="flat"&&m.dpi===72).reduce((a,v)=>a+v.visits,0)});

mkdirSync(outputDirectory,{recursive:true});
const frozen={
 "cropbox-ancestry.pdf":"a7b07a4ef8f6256ddf74cab80a25ced2c32e2273f70740f5fd92de70306abd27",
 "cropbox-flat-control.pdf":"8a9b40b1d2fbfbad2113ea738c5aa9adeb52391f8114fe475aaa77408c9493b5",
 "oracle.json":"50124611b6117d14cb07f18d77fc19d6ed0267ac772a201f17ba76bc23fcf21b",
 "oracle-model-checks.json":"44c8e182dbebc0074758160a9d334a102f4f97d544796fa8d9e7e5ad908ddd57"
};
for(const file of collected.get("cropAncestryArtifacts")){
 const bytes=file.base64?b64decode(file.base64):utf8(file.text);
 if(sha256(bytes)!==frozen[file.name])throw Error("Frozen identity changed: "+file.name);
 writeFileSync(resolve(outputDirectory,file.name),bytes);
}
