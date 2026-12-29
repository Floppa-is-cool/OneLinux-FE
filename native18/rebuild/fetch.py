#!/usr/bin/env python3
"""Download exact inputs without running any package scripts."""
import hashlib,sys,subprocess,concurrent.futures as cf
from pathlib import Path
out=Path(sys.argv[1])
out.mkdir(parents=True,exist_ok=True)
def fetch(row):
    sha,url,name=row.split()
    assert Path(name).name==name and url.startswith('https://')
    dest=out/name
    def ok(p):return p.exists() and hashlib.file_digest(p.open('rb'),'sha256').hexdigest()==sha
    if ok(dest):return True
    tmp=dest.with_suffix('.partial')
    for u in dict.fromkeys([url,url.replace('%2b','+').replace('%2B','+'),url.replace('+','%2B')]):
        if not subprocess.call(['curl','-fsL','--max-time','90','--retry','1','-o',str(tmp),u]) and ok(tmp):
            tmp.replace(dest)
            return True
    print('MISSING',name,flush=True)
    return False
rows=[line for lock in sys.argv[2:] for line in Path(lock).read_text().splitlines() if line.strip()]
assert len({r.split()[2] for r in rows})==len(rows)
with cf.ThreadPoolExecutor(10) as pool:
    count=sum(pool.map(fetch,rows))
print(count,'verified of',len(rows))
sys.exit(count!=len(rows))
