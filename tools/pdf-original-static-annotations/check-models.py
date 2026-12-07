# SPDX-License-Identifier: MIT
# Independent analytic visibility-model check, not a PDF renderer.
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
plan=json.loads((ROOT/"capture-plan.json").read_text())
for case in plan["cases"]:
    o=json.loads((ROOT/case["oracleFile"]).read_text())
    for dpi in (72,144):
        scale=dpi//72
        for name,visible in o["negativeVisibilityModels"].items():
            wrong=visits=0
            for r in o["regions"]:
                area=r["rect"][2]*r["rect"][3]*scale*scale;visits+=area
                if r.get("annotation") and not r["id"].endswith("/gap"):
                    value=[0,0,0] if visible[r["index"]] else [255,255,255]
                    if value!=r["rgb"]:wrong+=area
            assert {"wrong":wrong,"visits":visits}==o["modelChecks"][str(dpi)][name] and wrong>0
            print(case["id"],name,dpi,wrong,visits)
