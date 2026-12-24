"""Compare Bats backends using only synthetic test suites in temporary homes."""
import os
from pathlib import Path
import subprocess
import tempfile
import time

for backend in ("serial", "parallel", "rust-parallel", "rush", "adapt-rust", "adapt-rush"):
    for scenario in ("pass", "plain", "abort"):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            args = ["bats", "--tap"]
            if backend != "serial":
                args += ["--jobs", "2", "--parallel-binary-name",
                         "fixture-adapter" if backend.startswith("adapt-") else backend]
            if scenario == "abort":
                args += ["--abort"]
            for i in (1, 2, 3):
                script = root / (f"case{i}.bats" if scenario == "plain" else f"case {i}.bats")
                if scenario != "abort":
                    action = "sleep 0.3" if i == 1 else "true"
                else:
                    action = "false" if i == 1 else 'sleep 0.5; echo done >> "$HOME/late"'
                script.write_text(f'@test "test {i}" {{\n echo {i} >> "$HOME/started"\n {action}\n}}\n')
                args.append(script.name)
            p = subprocess.run(args, cwd=d, env={"HOME": d, "PATH": os.environ["PATH"],
                                "LC_ALL": "C", "FIXTURE_BACKEND": backend.removeprefix("adapt-")}, capture_output=True, text=True, timeout=15)
            if scenario == "abort":
                time.sleep(0.6)
            starts = root / "started"
            print(backend, scenario, p.returncode, "late:", (root / "late").exists(),
                  sorted(starts.read_text().split()) if starts.exists() else [],
                  [line for line in p.stdout.splitlines() if line.startswith(("ok ", "not ok "))])
