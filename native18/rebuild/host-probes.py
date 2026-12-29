"""Inject CPU controls only into the private host harness copy."""
from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text()
needle='        activate(run)'
assert s.count(needle)==1
p.write_text(s.replace(needle,needle+'''
        sp.run(['/tmp/live-control'],check=True,timeout=50)
        grid=sp.Popen(['/usr/local/bin/static-grid','--show-30s'])
        try:
            time.sleep(4)
            assert grid.poll() is None
            sp.run(['/usr/bin/python3','/opt/fe/frame-audit.py','--pattern'],check=True,timeout=25)
        finally:end(grid)
'''))
