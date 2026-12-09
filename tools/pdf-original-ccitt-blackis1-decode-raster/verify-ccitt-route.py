# SPDX-License-Identifier: MIT
from pathlib import Path
import json,hashlib
p=Path(__file__).resolve().parent
expected="466f45c2a61a698152fb5400c27e56ff2ceb73dcb71fde3fc366a502308eaab0"
assert hashlib.sha256((p/"reference-module-observer.mjs").read_bytes()).hexdigest()=="317924ed1e1401e06d6d4d6cb0ff56a2039019719827087bb95d6f8373922363"
rows=json.loads((p/"reference-renders.json").read_text())["records"]
records=[]
for row in rows:
 if row["engine"]!="pdfjs":continue
 stderr=p/row["output"];stderr=stderr.with_suffix(".stderr")
 lines=stderr.read_text().splitlines()
 events=[]
 for line in lines:
  try:r=json.loads(line)
  except json.JSONDecodeError:continue
  if r.get("kind")=="wasm-input-identity":events.append(r)
 observed=[e for e in events if e["bytes"]==103671 and e["sha256"]==expected]
 assert observed,("required exact CCITT Wasm bytes not observed; hold without forcing another route",row["dpi"])
 records.append(dict(dpi=row["dpi"],decoder_wasm_observed=True,events=events,stderr_sha256=hashlib.sha256(stderr.read_bytes()).hexdigest()))
assert len(records)==2 and {r["dpi"] for r in records}=={72,144}
out=dict(status="Exact approved decoder bytes observed in both PDF.js processes",decoder_bytes=103671,decoder_sha256=expected,observer_sha256="317924ed1e1401e06d6d4d6cb0ff56a2039019719827087bb95d6f8373922363",records=records,no_fallback_or_jbig2_coverage_claim=True)
(p/"reference-decoder-identity.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(dict(pdfjs_views=2,exact_ccitt_wasm_observed=True)))
