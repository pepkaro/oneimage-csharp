# SPDX-License-Identifier: MIT
from pathlib import Path
import subprocess,json
P=Path(__file__).resolve().parent;r=subprocess.run(['node','analytic-self-test.mjs'],cwd=P,capture_output=True,text=True)
assert r.returncode==0,(r.stdout,r.stderr)
a=json.loads((P/'analytic-node-check.json').read_text());assert a['synthetic_only'] and a['not_native_PDF_evidence'] and a['disjoint_guards']==20
assert [q['visits'] for q in a['rows']]==[31360,125440] and all(q['wrong']==0 for q in a['rows'])
(P/'self-test-receipt.json').write_text(json.dumps(a,indent=2)+'\n');print(r.stdout.strip())
