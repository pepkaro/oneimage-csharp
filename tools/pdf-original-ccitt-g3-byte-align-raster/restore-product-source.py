# SPDX-License-Identifier: MIT
from pathlib import Path
import urllib.request,concurrent.futures,json,hashlib
P=Path(__file__).resolve().parent;meta=json.loads((P/'rebuilt-source-inputs.json').read_text());assert meta['pin']=='eb47d5a0155bdb38f6fc7b08a5fa7279fd004a12';items=meta['files']
def get(a):
 assert (a['path'].startswith('src/OneImage/') or a['path'].startswith('src/OneImage.Pdf/')) and (a['path'].endswith('.cs') or a['path']=='src/OneImage/Color/Data/generic-cmyk.bin')
 with urllib.request.urlopen('https://raw.githubusercontent.com/pepkaro/oneimage-csharp/'+meta['pin']+'/'+a['path'],timeout=45) as r:b=r.read()
 assert len(b)==a['bytes'] and hashlib.sha256(b).hexdigest()==a['sha256'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==a['git_blob_sha']
 q=P/'source'/a['path'];q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:list(pool.map(get,items))
print(json.dumps(dict(product_source_files=len(items),pin=meta['pin'],all_exact=True,no_test_assets=True)))
