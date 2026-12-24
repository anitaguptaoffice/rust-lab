"""Build compact public evidence tables. Run from repository root."""
import csv
import json
import re
import tarfile
import subprocess
from pathlib import Path
from probe import CACHE, TARGETS, AGENT

OUT = Path(__file__).parent
sources = {
    "list.md": "https://raw.githubusercontent.com/sts10/rust-command-line-utilities/main/README.md",
    "365d.json": "https://formulae.brew.sh/api/analytics/install-on-request/365d.json",
    "formula.json": "https://formulae.brew.sh/api/formula.json",
    "by_inst": "https://popcon.debian.org/by_inst",
    **{f"{s}.db": f"https://geo.mirror.pkgbuild.com/{s}/os/x86_64/{s}.db"
       for s in ["core", "extra"]},
}


def fetch():
    CACHE.mkdir(parents=True, exist_ok=True)
    for name, url in sources.items():
        path = CACHE / name
        if not path.exists():
            subprocess.run(["curl", "-A", AGENT, "-fsSL", "--remove-on-error",
                            "-o", str(path), url], check=True)
    for name, query in [("stars", "topic:cli stars:>5000"),
                        ("ci", "topic:continuous-integration stars:>1000")]:
        path = CACHE / f"{name}.json"
        if not path.exists():
            path.write_bytes(subprocess.check_output([
                "gh", "api", "-X", "GET", "search/repositories", "-f",
                "q=" + query, "-f", "sort=stars", "-f", "per_page=100"]))


def load(name):
    return json.loads((CACHE / f"{name}.json").read_text())


def write(name, header, rows):
    with (OUT / name).open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)


def pool():
    formulas = {f["name"]: f for f in load("formula")}
    deb = {}
    for line in (CACHE / "by_inst").read_text(errors="replace").splitlines():
        parts = line.split()
        if len(parts) >= 4 and parts[0].isdigit():
            deb[parts[1]] = parts[2:4]
    arch = set()
    for db in ["core", "extra"]:
        with tarfile.open(CACHE / f"{db}.db") as tar:
            for member in tar:
                if member.name.endswith("/desc"):
                    arch.add(member.name.split("/")[0].rsplit("-", 2)[0])
    tags = {}
    for group in ["stars", "ci"]:
        for item in load(group)["items"]:
            tags.setdefault(item["html_url"].lower(), []).append(group)
    replacements = {}
    for line in (CACHE / "list.md").read_text().splitlines():
        hit = re.match(r"\|([^|]+)\|\s*\[([^]]+)\]\(https://github.com/([\w.-]+/[\w.-]+)\)", line)
        if hit:
            replacements.setdefault(hit[1].strip(), []).append(hit[3])
    counts = {}
    for item in load("365d")["items"]:
        n = item["formula"]
        f = formulas.get(n)
        if not f or "@" in n or not f.get("executables") or f["disabled"]:
            continue
        counts[n] = counts.get(n, 0) + int(item["count"].replace(",", ""))
    rows = []
    for n in sorted(counts, key=counts.get, reverse=True)[:500]:
        f = formulas[n]
        urls = f["homepage"] + " " + f["urls"]["stable"]["url"]
        repo = re.search(r"https://github.com/[\w.-]+/[\w.-]+", urls)
        url = repo[0].removesuffix(".git").lower() if repo else ""
        rust = "rust" in f["build_dependencies"]
        rows.append([n, counts[n], *deb.get(n, ["", ""]), int(n in arch),
                     "+".join(tags.get(url, [])), int(rust), f["homepage"],
                     " ".join(sorted({alt for tool in f["executables"]
                                      for alt in replacements.get(tool.removeprefix("g") if n in {"coreutils", "grep", "gnu-sed", "findutils"} else tool, [])}))])
    write("pool.csv", "name requests deb_inst deb_vote arch gh_topic rust_build homepage curated_leads", rows)
    print(load("365d")["end_date"], len(counts), len(rows))


def evidence():
    rows = []
    for n in TARGETS:
        gh = load("github-" + n)
        crates = load("crates-" + n)
        assert not gh["incomplete_results"], n
        up = CACHE / f"up-{n}.json"
        issues = json.loads(up.read_text()) if up.exists() else []
        hints = [x["url"] for x in issues if re.search(
            r"\b(rust|slow|faster|speed|incremental|performance|perf|parallel|memory)\b",
            x["title"], re.I)]
        rows.append([n, gh["total_count"], " ".join(i["full_name"] for i in gh["items"]),
                     crates["meta"]["total"], " ".join(i["name"] for i in crates["crates"]),
                     len(issues) if up.exists() else "", " ".join(hints)])
    write("search.csv", "name gh_total gh_hits crates_total crates_hits titles_screened title_leads", rows)


if __name__ == "__main__":
    fetch()
    pool()
    if all((CACHE / f"{s}-{n}.json").exists() for n in TARGETS for s in ("github", "crates")):
        evidence()
