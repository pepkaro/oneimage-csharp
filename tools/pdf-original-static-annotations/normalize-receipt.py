# SPDX-License-Identifier: MIT
# Convert only this exact driver's measured capture receipt to the verifier schema.
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parent
raw=json.loads((ROOT/"reference-renders.json").read_text());rows=[]
assert raw["render_count"]==12
for record in raw["records"]:
    settings=record["settings"]
    assert settings["annotations"]=="view" and settings["intent"]=="display" and settings["background"]=="white"
    if record["engine"]=="pdfjs":
        assert record["metadata"]["annotations"]=="view" and record["metadata"]["intent"]=="display"
        assert record["metadata"]["build"]=="0a4153349" and record["metadata"]["runtime"]=="v24.22.3"
    file=ROOT/record["output"];assert hashlib.sha256(file.read_bytes()).hexdigest()==record["sha256"]
    rows.append({"id":record["id"],"dpi":record["dpi"],"engine":record["engine"],"version":record["metadata"]["version"],"inputSha256":record["input_sha256"],"page":record["page"],"annotations":"view","intent":"display","background":[255,255,255,255],"pageBox":"CropBox","physicalScale":record["dpi"]/72,"png":record["output"],"pngSha256":record["sha256"]})
(ROOT/"captures.json").write_text(json.dumps({"captures":rows},indent=2)+"\n")
print("Normalized",len(rows),"measured records; now run verify-captures.py")
