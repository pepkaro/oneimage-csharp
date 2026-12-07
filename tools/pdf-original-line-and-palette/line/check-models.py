# SPDX-License-Identifier: MIT
# Analytic original model controls only. This is not a PDF renderer.
from pathlib import Path
import json
p=Path(__file__).resolve().parent
plan=json.loads((p/"capture-plan.json").read_text())
o=json.loads((p/plan["oracleFile"]).read_text())
def box(x,y,l,b,w,h):
    return l<x<l+w and b<y<b+h
def ell(x,y,l):
    return box(x,y,l,104,40,6) or box(x,y,l,110,6,18)
def controls(x,y):
    return (ell(x,y,176) or ell(x,y,256) or box(x,y,20,40,32,8)
            or box(x,y,100,40,32,8) or box(x,y,190,36,12,16)
            or box(x,y,270,36,12,16) or box(x,y,310,8,4,4))
models={
    "literal":lambda x,y:ell(x,y,16) or ell(x,y,96) or controls(x,y),
    "rebuild-L-and-BS":lambda x,y:box(x,y,20,112,32,8) or box(x,y,110,108,12,16) or controls(x,y),
    "rebuild-L-default-width":lambda x,y:box(x,y,20,115.5,32,1) or box(x,y,115.5,108,1,16) or controls(x,y),
    "omit-horizontal-AP":lambda x,y:ell(x,y,96) or controls(x,y),
    "omit-vertical-AP":lambda x,y:ell(x,y,16) or controls(x,y),
    "omit-both-APs":controls,
}
out={}
for dpi in (72,144):
    s=dpi//72
    out[str(dpi)]={}
    for name,black in models.items():
        visits=wrong=0
        for reg in o["regions"]:
            l,b,w,h=reg["rect"]
            for py in range(b*s,(b+h)*s):
                for px in range(l*s,(l+w)*s):
                    visits+=1
                    got=0 if black((px+0.5)/s,(py+0.5)/s) else 255
                    wrong+=got!=reg["rgb"][0]
        actual={"visits":visits,"wrong":wrong}
        assert actual==o["modelChecks"][str(dpi)][name]
        assert wrong==0 if name=="literal" else wrong>0
        out[str(dpi)][name]=actual
print(json.dumps({"analyticOnly":True,"models":out,"rendererCaptures":0,"productExecutions":0},indent=2))
