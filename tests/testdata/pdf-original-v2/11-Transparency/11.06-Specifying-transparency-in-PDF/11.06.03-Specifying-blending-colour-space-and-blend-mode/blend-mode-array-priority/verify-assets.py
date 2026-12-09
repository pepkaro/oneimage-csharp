# SPDX-License-Identifier: MIT
from pathlib import Path
from PIL import Image
import hashlib,json
p=Path(__file__).resolve().parent;j=json.loads((p/'provenance.json').read_text())
assert hashlib.sha256((p/'original.pdf').read_bytes()).hexdigest()==j['pdf']['sha256']
assert hashlib.sha256((p/'oracle.json').read_bytes()).hexdigest()==j['oracle_sha256']
for r in j['expected']:
 assert hashlib.sha256((p/r['file']).read_bytes()).hexdigest()==r['sha256'];assert Image.open(p/r['file']).size==(r['width'],r['height'])
print('Exact original, oracle and two expected PNGs verified')
