# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Original PDF corpus contributors
"""Decode each original page Contents piece with its own ordinary filter dictionary."""
from author_support import *
import zlib,sys
C=json.loads((P/'config.json').read_text());black=[0,0,0];white=[255,255,255]
def paint(x):
 return [f'0 g {x} 40 64 32 re f\n',f'1 g {x+16} 48 32 16 re f\n',f'0 g {x+32} 52 8 8 re f\n']
def frame(x):
 return [dict(rect=[x,40,64,8],rgb=black),dict(rect=[x,64,64,8],rgb=black),dict(rect=[x,48,16,16],rgb=black),dict(rect=[x+48,48,16,16],rgb=black)]
def correct(x):return frame(x)+[dict(rect=[x+32,52,8,8],rgb=black)]
parts=paint(16);first=parts[0].encode('ascii');second=parts[1].encode('ascii');third=parts[2].encode('ascii')
flate=zlib.compress(first,9);hexdata=second.hex().upper().encode('ascii')+b'>\n';ctrl=zlib.compress(''.join(paint(144)).encode('ascii'),9)
assert zlib.decompress(flate)==first and bytes.fromhex(hexdata.split(b'>')[0].decode())==second
assert len(hexdata.split(b'>')[0])%2==0 and zlib.decompress(ctrl)==''.join(paint(144)).encode('ascii')
for n,b in [('subject-flate.bin',flate),('subject-asciihex.txt',hexdata),('control-flate.bin',ctrl)]: (P/n).write_bytes(b)
regions=[];all_model=[]
for name,x in [('subject',16),('single-Flate-control',144),('unfiltered-control',272),('flat-control',400)]:
 all_model.extend(correct(x))
 for n,rect,rgb in [('bottom',[x+4,42,56,4],black),('top',[x+4,66,56,4],black),('left-frame',[x+2,50,12,12],black),('right-frame',[x+50,50,12,12],black),('white-left',[x+20,50,8,12],white),('white-right',[x+42,50,4,12],white),('island',[x+34,54,4,4],black),('above',[x,76,64,4],white),('below',[x,32,64,4],white),('left',[x-8,42,4,24],white),('right',[x+68,42,4,24],white)]:
  regions.append(dict(id=name+'/'+n,rect=rect,rgb=rgb))
all_model.append(dict(rect=[496,96,8,8],rgb=black))
for n,rect,rgb in [('orientation',[498,98,4,4],black),('upper-paper',[8,88,472,4],white),('lower-paper',[8,12,472,4],white),('left-paper',[2,24,4,48],white)]:regions.append(dict(id='page/'+n,rect=rect,rgb=rgb))
# The flat control uses disjoint final rectangles; it does not repeat the white-over-black painting program.
flat=''.join(f'0 g {a} {b} {w} {h} re f\n' for a,b,w,h in [v['rect'] for v in correct(400)])+'0 g 496 96 8 8 re f\n'
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {C["width"]} {C["height"]}] /CropBox [0 0 {C["width"]} {C["height"]}] /Resources << >> /Contents [4 0 R 5 0 R 6 0 R 7 0 R 8 0 R 9 0 R] >>',stream(flate,'/Filter /FlateDecode'),stream(hexdata,'/Filter /ASCIIHexDecode'),stream(third),stream(ctrl,'/Filter /FlateDecode'),stream(''.join(paint(272))),stream(flat)]
finish(dict(title=C['title'],id=C['slug'],**{'class':C['cls']},method=C['method'],section=C['section'],comment='7.4.1 and7.7.3.3: decode each Contents stream with its own filter before concatenation.',all_probe_model=all_model),objects,dict(width=C['width'],height=C['height'],regions=regions),{'literal-correct':correct(16),'omit-first-Flate-piece':[dict(rect=[48,52,8,8],rgb=black)],'omit-ASCIIHex-white-piece':[dict(rect=[16,40,64,32],rgb=black)],'omit-following-unfiltered-piece':frame(16)})
dump(C['proof'],dict(license='MIT',clauses=['7.4.1 stream filters','7.3.8 stream dictionaries','7.7.3.3/Table30 Contents'],subject_streams=[dict(object=4,Filter='FlateDecode',decoded=parts[0],encoded_sha256=H(flate)),dict(object=5,Filter='ASCIIHexDecode',decoded=parts[1],encoded_sha256=H(hexdata),hex_digits=len(hexdata)-2,even_digits=True,EOD=True),dict(object=6,Filter=None,decoded=parts[2])],controls=['One Flate stream with all three independently authored control operations','One unfiltered stream with all three operations','Disjoint final black rectangles and island, no white overpaint'],Content_stream_count=6,minimum_probe_margin_points=2,decoder_checks='Independent zlib and hex decoding equal the literal source command bytes; original encoded bytes retained',encoder=dict(python=sys.version,zlib_compile=zlib.ZLIB_VERSION,zlib_runtime=zlib.ZLIB_RUNTIME_VERSION,level=9),scope='One page-container per-stream filter-isolation integration assertion; zero new Flate/ASCIIHex, predictor, filter-array, parameter, general concatenation or upstream equivalence credit. No odd nibble or malformed/wrongly encoded input is created.'))
