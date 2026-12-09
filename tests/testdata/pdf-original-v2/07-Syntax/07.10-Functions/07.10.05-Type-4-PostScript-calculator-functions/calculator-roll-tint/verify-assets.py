# SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib,json
from PIL import Image
p=Path(__file__).resolve().parent
j=json.loads((p/'provenance.json').read_text())
assert hashlib.sha256((p/'original.pdf').read_bytes()).hexdigest()==j['pdf']['sha256']
assert hashlib.sha256((p/'oracle.json').read_bytes()).hexdigest()==j['oracle_sha256']
for r in j['expected']:
 b=(p/r['file']).read_bytes();assert hashlib.sha256(b).hexdigest()==r['sha256'];assert Image.open(p/r['file']).size==(r['width'],r['height'])
print('Original, oracle and two selected expected captures verified')
