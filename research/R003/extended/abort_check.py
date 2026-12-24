"""Observe completion before and after a parallel runner reports a failure."""
import os
from pathlib import Path
import subprocess
import tempfile
import time

worker = """#!/bin/sh
case "$1" in
  failing)
    for i in $(seq 1 100); do
      if test -e ready; then touch failure; exit 7; fi
      sleep .01
    done
    exit 99 ;;
  running)
    touch ready
    sleep 1
    touch finished ;;
  pending) touch pending ;;
esac
"""

for binary, flags in [("parallel", ["--halt", "now,fail=1"]),
                      ("rust-parallel", ["--exit-on-error"])]:
    for repeat in range(3):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            (root / "worker").write_text(worker)
            started = time.monotonic()
            result = subprocess.run(
                [binary, "-j", "2", *flags, "--", "sh", "./worker", "{}"],
                input=b"failing\nrunning\npending\n", cwd=root,
                env={"PATH": os.environ["PATH"], "HOME": path, "LC_ALL": "C"},
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=8)
            elapsed = time.monotonic() - started
            at_exit = (root / "finished").exists()
            assert result.returncode and (root / "failure").exists(), binary
            time.sleep(1.2)
            print(binary, repeat + 1, result.returncode, round(elapsed, 3),
                  "finished_at_exit", at_exit, "finished_after_grace",
                  (root / "finished").exists(), "pending_started", (root / "pending").exists())
