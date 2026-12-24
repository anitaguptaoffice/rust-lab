#!/usr/bin/env bash
# Run once in a generated repository, before editing template files.
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ $# != 1 || ! "$1" =~ ^[a-z][a-z0-9_-]*$ || "$1" == rust-starter ]]; then
  echo "Usage: ./scripts/init-project.sh <lowercase-package-name> (rust-starter is reserved)" >&2
  exit 2
fi

python3 - "$1" <<'PY'
import json
from pathlib import Path
import subprocess
import sys
import tempfile

name = sys.argv[1]
old = "rust-starter"
manifest = Path("Cargo.toml")
lock = Path("Cargo.lock")
config = Path(".cursor/environment.json")
readme = Path("README.md")
agents = Path("AGENTS.md")
bootstrap = Path(".agents/skills/rust-project-bootstrap")
files = [manifest, lock, readme, agents]
if config.exists() or config.is_symlink():
    files.append(config)
if any(p.is_symlink() for p in files):
    sys.exit("Expected regular template files")
original = {p: p.read_text() for p in files}
if f'name = "{name}"' in original[manifest].splitlines():
    print(f"{name} already initialized")
    sys.exit()
marker = "<!-- project-readme -->\n"
if any(original[p].count(f'"{old}"') != 1 for p in (manifest, lock)):
    sys.exit("Expected a fresh template. No files changed.")
if marker not in original[readme] or not original[readme].startswith("# Rust CLI template\n"):
    sys.exit("README.md has changed. No files changed.")
updated = {p: original[p].replace(f'"{old}"', f'"{name}"') for p in files}
updated[readme] = f"# {name}\n\n" + original[readme].split(marker, 1)[1]
updated[agents] = "".join(
    line for line in original[agents].splitlines(keepends=True)
    if not line.startswith(("- For project creation or environment provisioning,",
                            "- In a new copy whose package is still named"))
)
# Only prune clean, tracked launcher files. Preserve additions and local edits.
prune = []
if bootstrap.exists() and Path(".git").exists():
    if bootstrap.resolve() != Path.cwd() / bootstrap:
        sys.exit("Expected a regular bootstrap directory.")
    if subprocess.run(["git", "diff", "--quiet", "HEAD", "--", str(bootstrap)]).returncode:
        sys.exit("Bootstrap files changed or missing Git history. No files changed.")
    tracked = subprocess.check_output(["git", "ls-files", "-z", "--", str(bootstrap)])
    allowed = {"SKILL.md", "scripts/cursor-environment.py",
               "tests/test_environment.py", "tests/test_template.py"}
    prune = [bootstrap / name for name in allowed if bytes(bootstrap / name) in tracked.split(b"\0")]
    if any(p.resolve() != Path.cwd() / p or not p.is_file() for p in prune):
        sys.exit("Expected regular bootstrap files.")
if config in original:
    cursor = json.loads(original[config])
    if cursor.get("name") == old:
        cursor["name"] = name
        updated[config] = json.dumps(cursor, indent=2, ensure_ascii=False) + "\n"
    else:
        updated[config] = original[config]
# Validate with Cargo before updating the checkout. Keep the lockfile intact.
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp) / "probe"
    result = subprocess.run(["cargo", "new", "--quiet", "--offline", "--vcs", "none",
                    "--bin", "--name", name, str(root)])
    if result.returncode:
        sys.exit(result.returncode)
    for p in (manifest, lock):
        (root / p).write_text(updated[p])
    subprocess.run(["cargo", "metadata", "--locked", "--offline", "--format-version", "1",
                    "--manifest-path", str(root / manifest)], stdout=subprocess.DEVNULL, check=True)
for p in files:
    if updated[p] != original[p]:
        p.write_text(updated[p])
for p in prune:
    p.unlink()
for directory in (bootstrap / "scripts", bootstrap / "tests", bootstrap):
    if directory.is_dir() and not any(directory.iterdir()):
        directory.rmdir()
print(f"Initialized {name}")
PY
