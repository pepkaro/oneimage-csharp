// SPDX-License-Identifier: MIT
// Passive identity observation only: forward the same arguments and native result.
import {createHash} from 'node:crypto';
for(const api of ['compile','instantiate']){
 const native=WebAssembly[api];
 WebAssembly[api]=function(source,...args){
  if(source instanceof ArrayBuffer||ArrayBuffer.isView(source)){
   const bytes=source instanceof ArrayBuffer?Buffer.from(source):Buffer.from(source.buffer,source.byteOffset,source.byteLength);
   process.stderr.write(JSON.stringify({kind:'wasm-input-identity',api,bytes:bytes.length,sha256:createHash('sha256').update(bytes).digest('hex')})+'\n');
  }
  return Reflect.apply(native,this,[source,...args]);
 };
}
