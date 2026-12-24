"""Exercise the uninitialized template in disposable working copies."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[4]


class TemplateTest(unittest.TestCase):
    def test_initialization(self):
        for mode in ("default", "absent", "custom"):
            with self.subTest(cursor=mode), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp) / "new project"
                root.mkdir()
                for item in ("Cargo.toml", "Cargo.lock", "rust-toolchain.toml", "README.md", "AGENTS.md"):
                    shutil.copy2(ROOT / item, root)
                shutil.copytree(ROOT / "src", root / "src")
                init = root / "scripts/init-project.sh"
                for folder in ("scripts", ".agents", ".codex"):
                    shutil.copytree(ROOT / folder, root / folder, ignore=shutil.ignore_patterns("__pycache__"))
                bootstrap = root / ".agents/skills/rust-project-bootstrap"
                subprocess.run(["git", "init", "-q"], cwd=root, check=True)
                subprocess.run(["git", "remote", "-v"], cwd=root, check=True)
                subprocess.run(["git", "add", "."], cwd=root, check=True)
                subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
                                "-c", "commit.gpgSign=false", "commit", "-qm", "Template"], cwd=root, check=True)
                config = root / ".cursor/environment.json"
                if mode != "absent":
                    config.parent.mkdir()
                    shutil.copy2(ROOT / ".cursor/environment.json", config)
                if mode == "custom":
                    config.write_text('{"name":"existing","install":"custom"}')

                def snapshot():
                    return {p: p.read_bytes() for p in root.rglob("*") if p.is_file() and ".git" not in p.parts}

                def initialize(name, success=True):
                    result = subprocess.run([init, name], cwd=root, capture_output=True, text=True)
                    self.assertEqual(result.returncode == 0, success, (name, result.stderr))

                before = snapshot()
                for invalid in ("rust-starter", "bad/name", "fn"):
                    initialize(invalid, False)
                    self.assertEqual(snapshot(), before)

                name = "sample-cli"
                skill = bootstrap / "SKILL.md"
                skill.write_text("local edit")
                changed = snapshot()
                initialize(name, False)
                self.assertEqual(snapshot(), changed)
                skill.write_bytes(before[skill])
                initialize(name)
                self.assertFalse(bootstrap.exists())
                self.assertNotIn("rust-project-bootstrap", (root / "AGENTS.md").read_text())
                for retained in (".agents/skills/rust-anything/SKILL.md",
                                 ".codex/environments/environment.toml", "scripts/setup-env.sh"):
                    self.assertEqual((root / retained).read_bytes(), before[root / retained])
                if mode == "default":
                    self.assertEqual(json.loads(config.read_text())["name"], name)
                elif mode == "custom":
                    self.assertEqual(config.read_bytes(), before[config])
                else:
                    self.assertFalse(config.parent.exists())

                readme = root / "README.md"
                self.assertTrue(readme.read_text().startswith(f"# {name}\n"))
                self.assertNotIn("<!-- project-readme -->", readme.read_text())
                with readme.open("a") as notes:
                    notes.write("Project notes\n")
                after = snapshot()
                initialize(name)
                initialize("different", False)
                self.assertEqual(snapshot(), after)
                subprocess.run(
                    ["./scripts/setup-env.sh", "--local"], cwd=root, check=True,
                    env={**os.environ, "CARGO_NET_OFFLINE": "true"}, stdout=subprocess.DEVNULL,
                )
                output = subprocess.check_output(
                    ["cargo", "run", "--locked", "--offline", "--quiet"], cwd=root, text=True
                )
                self.assertEqual(output.strip(), f"{name} 0.1.0")


if __name__ == "__main__":
    unittest.main()
