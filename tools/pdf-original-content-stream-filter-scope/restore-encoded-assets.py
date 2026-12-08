# SPDX-License-Identifier: MIT
from pathlib import Path
import base64,hashlib,json
p=Path(__file__).resolve().parent
for row in json.loads((p/'encoded-assets.json').read_text())['assets']:
 assert row['file']=='control-flate.bin' and row['encoding']=='base64'
 b=base64.b64decode(row['data'],validate=True)
 assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
 target=p/row['file']
 if target.exists():assert target.read_bytes()==b
 else:target.write_bytes(b)
 print(row['file'],len(b),hashlib.sha256(b).hexdigest())
