"""Refresh public search results serially per service. Run from the repository root."""
import json
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

CACHE = Path(".local/r003")
AGENT = "rust-lab (https://github.com/anitaguptaoffice/rust-lab)"
TARGETS = """xcbeautify actionlint xclogparser xcresultparser kubeconform xcodegen
swiftlint shellcheck bats-core helmfile terraform-docs xmlstarlet yamllint swiftgen
git-lfs kustomize xctesthtmlreport docker-compose watchman cocoapods
swiftformat clang-format automake podman-compose ansible-lint swift-format
git-filter-repo hadolint moreutils openapi-generator git-flow gradle
shfmt ccache bazelisk cloc lcov grpcurl parallel git-delta meson
libtool gettext cfn-lint stern gomplate sourcekitten jsonnet""".split()


def probe(service, name):
    if service == "github":
        cmd = ["gh", "api", "-X", "GET", "search/repositories", "-f",
               f"q={name} language:Rust fork:false", "-f", "per_page=10", "-f", "sort=stars"]
    else:
        cmd = ["curl", "-fsSL", "--max-time", "20", "-A", AGENT,
               "https://crates.io/api/v1/crates?per_page=10&q=" + urllib.parse.quote(name)]
    return json.loads(subprocess.check_output(cmd, timeout=30))


def scan(service, targets):
    assert service in ("github", "crates")
    CACHE.mkdir(parents=True, exist_ok=True)
    for name in targets:
        path = CACHE / f"{service}-{name}.json"
        if path.exists():
            continue
        try:
            path.write_text(json.dumps(probe(service, name)))
        except (ValueError, subprocess.SubprocessError):
            print("Missing", name, flush=True)
        time.sleep(2.2 if service == "github" else 1.1)


if __name__ == "__main__":
    scan(sys.argv[1], TARGETS)
