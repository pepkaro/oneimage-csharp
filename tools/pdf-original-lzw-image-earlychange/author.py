# SPDX-License-Identifier: MIT
"""Original bounded LZW image integration witness; no imported image assets or encoder."""
from pathlib import Path
import json,hashlib
from author_support import stream,finish,dump
P=Path(__file__).resolve().parent;c=json.loads((P/'config.json').read_text());H=lambda b:hashlib.sha256(b).hexdigest()
# An authored ramp creates normal dictionary growth, followed by four endpoint rows.
raw=bytes(range(256))+bytes(v for row in range(4) for block in range(4) for v in [0 if (row+block)%2==0 else 255]*8)
assert len(raw)==32*12

def encode(data,early):
 table={bytes([i]):i for i in range(256)};next_code=258;codes=[256];phrase=b''
 for b in data:
  extended=phrase+bytes([b])
  if extended in table:phrase=extended;continue
  assert phrase;codes.append(table[phrase]);table[extended]=next_code;next_code+=1;assert next_code<4096;phrase=bytes([b])
 if phrase:codes.append(table[phrase])
 codes.append(257)
 # Pack valid codes using the receiving table's synchronized code-width schedule.
 width=9;available=258;previous=False;acc=0;bits=0;out=bytearray();trace=[]
 for index,code in enumerate(codes):
  trace.append(dict(index=index,code=code,bits=width));assert 0<=code<1<<width
  acc=(acc<<width)|code;bits+=width
  while bits>=8:bits-=8;out.append((acc>>bits)&255)
  if code==256:width=9;available=258;previous=False
  elif code!=257:
   if previous:
    available+=1
    if width<12 and available+early==1<<width:width+=1
   previous=True
 if bits:out.append((acc<<(8-bits))&255)
 return bytes(out),trace

def decode_valid(encoded,early):
 # Independent expansion from a bit reader and full byte-string dictionary.
 pos=0;bits=9;dictionary={i:bytes([i]) for i in range(256)};next_code=258;last=None;result=bytearray();events=[]
 while True:
  assert pos+bits<=len(encoded)*8
  code=0
  for n in range(bits):code=(code<<1)|((encoded[(pos+n)//8]>>(7-(pos+n)%8))&1)
  pos+=bits
  if code==256:dictionary={i:bytes([i]) for i in range(256)};next_code=258;bits=9;last=None;continue
  if code==257:
   assert all(((encoded[n//8]>>(7-n%8))&1)==0 for n in range(pos,len(encoded)*8));break
  item=dictionary.get(code)
  if item is None:assert last is not None and code==next_code;item=last+last[:1]
  result.extend(item)
  if last is not None:
   dictionary[next_code]=last+item[:1];next_code+=1
   if bits<12 and next_code+early==(1<<bits):
    events.append(dict(from_bits=bits,to_bits=bits+1,decoded_bytes=len(result),next_code=next_code));bits+=1
  last=item
 return bytes(result),events
enc0,t0=encode(raw,0);enc1,t1=encode(raw,1);assert enc0!=enc1
for early,b,t in [(0,enc0,t0),(1,enc1,t1)]:
 decoded,events=decode_valid(b,early);assert decoded==raw;assert len(events)==1 and events[0]['to_bits']==10;assert events[0]['decoded_bytes']<256
 assert t[0]['code']==256 and t[-1]['code']==257 and {x['bits'] for x in t}=={9,10}
 dump(f'encoder-check-{early}.json',dict(early_change=early,raw_bytes=len(raw),raw_sha256=H(raw),encoded_bytes=len(b),encoded_sha256=H(b),code_count=len(t),width_change_events=events,codes=t,valid_roundtrip=True))
# Exact source samples and both valid code streams are retained as authoring evidence.
(P/'original-samples.bin').write_bytes(raw);(P/'original-early0.lzw').write_bytes(enc0);(P/'original-early1.lzw').write_bytes(enc1)
black=[0,0,0];white=[255,255,255];xs=[16,176,336,496,656,816];names=['subject/early0-first','subject/early1','subject/early0-repeat','subject/default1','raw-control','flat-endpoints'];regions=[];all_model=[];subject_model=[]
content=['0 g']
for x,key in zip(xs[:5],['L0','L1','L0','LD','Raw']):content.append(f'q 128 0 0 48 {x} 32 cm /{key} Do Q')
for x,name in zip(xs,names):
 for row in range(4):
  y=32+(3-row)*4
  for block in range(4):
   paint=(row+block)%2==0;rgb=black if paint else white
   regions.append(dict(id=f'{name}/row{row}/block{block}',rect=[x+block*32+2,y+1,28,2],rgb=rgb))
   if paint:
    shape=dict(rect=[x+block*32,y,32,4],rgb=black);all_model.append(shape)
    if name.startswith('subject/'):subject_model.append(shape)
    if name=='flat-endpoints':content.append(f'{x+block*32} {y} 32 4 re f')
 for label,rect in [('above',[x+8,85,80,3]),('below',[x+8,24,80,3]),('left',[x-6,34,3,12]),('right',[x+134,34,8,12])]:regions.append(dict(id=f'{name}/{label}',rect=rect,rgb=white))
proof=dict(scope='Supplemental image rendering integration; existing parser decoder rules are already covered and receive no new credit',clauses=['7.4.4.2','7.4.4.3 Table8 EarlyChange','8.9.5.1'],source_sample_description='256 authored ramp values followed by128 endpoint samples; 32x12 Gray8, no predictor or interpolation',raw_sha256=H(raw),early0_sha256=H(enc0),early1_sha256=H(enc1),resource_order=['L0','L1','L0','LD-default','Raw','flat-endpoints'],independent_expected_tail='Four alternating rows of four 8-sample black/white blocks; each source sample4x4 points',scored_scope='Endpoint tail and exterior placement guards only; ramp colors unscored',wrong_model='Dropping image output after the initial 9-bit width is insufficient leaves missing black endpoint samples',negative_pdf_with_wrong_early_change=False,minimum_asserted_raw_offset=256,upstream_equivalence=False)
dump(c['proof'],proof)
extra='/Type /XObject /Subtype /Image /Width 32 /Height 12 /ColorSpace /DeviceGray /BitsPerComponent 8 /Interpolate false'
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {c["width"]} {c["height"]}] /Resources << /XObject << /L0 5 0 R /L1 6 0 R /LD 7 0 R /Raw 8 0 R >> >> /Contents 4 0 R >>',stream('\n'.join(content)+'\n'),stream(enc0,extra+' /Filter /LZWDecode /DecodeParms << /EarlyChange 0 >>'),stream(enc1,extra+' /Filter /LZWDecode /DecodeParms << /EarlyChange 1 >>'),stream(enc1,extra+' /Filter /LZWDecode'),stream(raw,extra)]
cfg=dict(title=c['title'],id=c['slug'],**{'class':c['cls']},method=c['method'],section=c['section'],comment='7.4.4.2/7.4.4.3 and 8.9.5.1: per-image EarlyChange 0/1/default at a normal 9-to-10-bit transition.',all_probe_model=all_model)
finish(cfg,objects,dict(width=c['width'],height=c['height'],regions=regions),{'literal-correct':subject_model,'truncate-after-initial-code-width':[]})
