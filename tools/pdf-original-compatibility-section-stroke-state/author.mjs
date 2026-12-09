// SPDX-License-Identifier: MIT
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import {fileURLToPath} from "node:url";
import {build,buildManifest} from "./author-core.mjs";
const P=path.dirname(fileURLToPath(import.meta.url)),hash=b=>crypto.createHash("sha256").update(b).digest("hex");
const out=build(),template=fs.readFileSync(path.join(P,"author-template.cs.txt"),"utf8");
let source=template;
for(const [token,value] of Object.entries({
 "@@PDF@@":Buffer.from(out["original.pdf"],"utf8").toString("base64"),
 "@@ORACLE@@":Buffer.from(out["oracle.json"],"utf8").toString("base64"),
 "@@PDF_HASH@@":hash(out["original.pdf"]),
 "@@ORACLE_HASH@@":hash(out["oracle.json"]),
 "@@VISITS@@":String(JSON.parse(out["model-proof.json"]).visits72)
}))source=source.replaceAll(token,value);
if(source.includes("@@"))throw Error("Unresolved template");
out["CompatibilitySectionStrokeStateTests.cs"]=source;
out["manifest.json"]=JSON.stringify(buildManifest(hash(out["original.pdf"]),hash(out["oracle.json"])),null,2)+"\n";
const expected=JSON.parse(fs.readFileSync(path.join(P,"frozen-inputs.json"),"utf8")).files;
for(const [name,text]of Object.entries(out)){
 const b=Buffer.from(text,"utf8"),e=expected[name];
 if(!e||e.bytes!==b.length||e.sha256!==hash(b))throw Error("Replay mismatch: "+name);
}
for(const[name,text]of Object.entries(out))fs.writeFileSync(path.join(P,name),text);
console.log(JSON.stringify({outputs:Object.keys(out).length,all_frozen_hashes_match:true,scope:"Generator replay only; not rendering"}));
