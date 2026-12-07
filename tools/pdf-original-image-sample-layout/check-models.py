# SPDX-License-Identifier: MIT
# Original deterministic sample-layout model check; this is not a PDF renderer.
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
p=json.loads((ROOT/"capture-plan.json").read_text())
for case in p["cases"]:
    oracle=json.loads((ROOT/case["oracleFile"]).read_text())
    raw=bytes.fromhex(case["sourceBytesHex"]);w=case["imageWidth"];grid=oracle["expectedGrid"]
    for model,expected in oracle["wrongModels"].items():
        for dpi in (72,144):
            scale=dpi//72;wrong=visits=0
            for probe in oracle["regions"]:
                visits+=probe["rect"][2]*probe["rect"][3]*scale*scale
                if not probe["id"].startswith("panel0/"):continue
                row,col=map(int,probe["id"].split("/r")[1].split("c"))
                if model=="omitted":observed=[255,255,255]
                elif case["bpc"]==16:
                    offset=(row*w+col)*6
                    observed=[max(0,min(1,-1+3*int.from_bytes(raw[offset+i:offset+i+2],"little")/65535))*255 for i in (0,2,4)]
                else:
                    bits=[(v>>(i if model=="lsb-first" else 7-i))&1 for v in raw for i in range(8)]
                    base=row*(w*3 if model=="continuous-rows" else 16)
                    observed=[bits[base+(channel*w+col if model=="planar-components" else col*3+channel)]*255 for channel in range(3)]
                if observed!=probe["rgb"]:wrong+=probe["rect"][2]*probe["rect"][3]*scale*scale
            assert {"wrong":wrong,"visits":visits}==expected[str(dpi)] and wrong>0
            print(case["id"],model,dpi,wrong,visits)
