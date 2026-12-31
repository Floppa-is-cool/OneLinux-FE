#!/usr/bin/python3 -I
"""udhcpc passes lease options through the environment. No shell evaluation."""
import json,os,sys
from pathlib import Path
if os.getenv('interface')=='wlan0' and sys.argv[1] in ('bound','renew','deconfig','nak'):
    dest=Path('/run/fe-radio/private/lease')
    pending=dest.with_suffix('.new')
    values={k:os.getenv(k,'')[:256] for k in ('ip','subnet','router','dns','lease')} if sys.argv[1] in ('bound','renew') else {}
    pending.write_text(json.dumps(values))
    pending.replace(dest)
