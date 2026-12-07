# SPDX-License-Identifier: MIT
from pathlib import Path
import json
p=Path(__file__).resolve().parent
plan=json.loads((p/"capture-plan.json").read_text())
o=json.loads((p/plan["cases"][0]["oracleFile"]).read_text())
for dpi in (72,144):
    s=dpi//72
    for model,shapes in o["negativeShapes"].items():
        wrong=visits=0
        for r in o["regions"]:
            area=r["rect"][2]*r["rect"][3]*s*s;visits+=area
            i=0 if r.get("cell")=="subject/RDN" else 1 if r.get("cell")=="subject/DNR" else -1
            if i<0:continue
            shape=shapes[i];black=shape=="full" or (r["part"]!="bar" if shape=="upper" else r["part"]!="gap" if shape=="normal" else False)
            if (0 if black else 255)!=r["rgb"][0]:wrong+=area
        assert {"wrong":wrong,"visits":visits}==o["modelChecks"][str(dpi)][model] and wrong>0
        print(model,dpi,wrong,visits)
