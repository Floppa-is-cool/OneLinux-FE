"""Non-root tests for primary, persistent and temporary home selection."""
from pathlib import Path
import tempfile, runpy
from unittest.mock import patch

session=runpy.run_path("stage/linux/fe-session.py")
choose=session["alternate_home"]
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    original=root/"original"
    original.mkdir()
    (original/"keep").write_text("unchanged")
    session["verify_home"](original)
    alt=root/"alt"
    alt.mkdir(mode=0o700)
    for case in ("first","next","unmounted","unsafe","link"):
        run=root/case
        run.mkdir()
        if case=="unsafe":alt.chmod(0o755)
        if case=="link":
            alt.chmod(0o700)
            (root/"symlink").symlink_to(alt)
        with patch("os.path.ismount",return_value=case!="unmounted"):
            chosen=choose(run,root/"symlink" if case=="link" else alt)
        if case in ("first","next"):
            assert chosen==alt and (run/"home-alternate").is_file()
            if case=="first":(chosen/"file").write_text("saved")
            else:assert (chosen/"file").read_text()=="saved"
        else:
            assert chosen==run/"temporary-home" and (run/"home-error").is_file()
    assert [p.name for p in original.iterdir()]==["keep"]
    assert (original/"keep").read_text()=="unchanged"
print("PASS home write probe, simulated persistent reuse, unmounted, permission and link checks")
