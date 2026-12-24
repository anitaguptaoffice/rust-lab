#!/usr/bin/env python3
"""B001 isolated mandb baseline harness.

Generates synthetic corpora in a temporary directory, never writes the
system man database, and records reference behaviour, timings and profiles.
Raw output belongs in ignored benchmarks/raw/.
"""

from __future__ import annotations

import argparse
import dbm.gnu
import gzip
import hashlib
import json
import os
import platform
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

SYSTEM_INDEX = Path("/var/cache/man/index.db")
SMALL_PAGES = 250
LARGE_PAGES = 4000
RUNS = 7
SECCOMP_RUNS = 7
PARAGRAPH = (
    "This synthetic paragraph exists to approximate a typical manual page body. "
    * 8
)


def sha256_file(path: Path) -> str | None:
    if not path.is_file():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def isolated_env(extra: dict[str, str] | None = None) -> dict[str, str]:
    env = os.environ.copy()
    env["LC_ALL"] = "C"
    env.pop("MANPATH", None)
    env.pop("MAN_DISABLE_SECCOMP", None)
    if extra:
        env.update(extra)
    return env


def run_cmd(
    args: list[str],
    extra_env: dict[str, str] | None = None,
    check: bool = False,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        args,
        env=isolated_env(extra_env),
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=check,
    )


def tool_version(args: list[str]) -> str:
    proc = run_cmd(args)
    text = (proc.stdout or proc.stderr).strip().splitlines()
    return text[0] if text else f"exit {proc.returncode}"


def dpkg_version(package: str) -> str:
    proc = run_cmd(["dpkg-query", "-W", "-f=${Package} ${Version}", package])
    if proc.returncode == 0 and proc.stdout.strip():
        return proc.stdout.strip()
    return "unavailable"


def collect_versions() -> dict[str, object]:
    cpu_model = "unknown"
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.is_file():
        for line in cpuinfo.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("model name"):
                cpu_model = line.split(":", 1)[1].strip()
                break
    return {
        "kernel": platform.release(),
        "machine": platform.machine(),
        "cpu_model": cpu_model,
        "cpu_count": os.cpu_count(),
        "python": sys.version.split()[0],
        "mandb": tool_version(["mandb", "--version"]),
        "whatis": tool_version(["whatis", "--version"]),
        "apropos": tool_version(["apropos", "--version"]),
        "lexgrog": tool_version(["lexgrog", "--version"]),
        "groff": tool_version(["groff", "--version"]),
        "gzip": tool_version(["gzip", "--version"]),
        "man_db_package": dpkg_version("man-db"),
        "groff_base_package": dpkg_version("groff-base"),
        "libgdbm_package": dpkg_version("libgdbm6t64"),
        "gzip_package": dpkg_version("gzip"),
        "profilers": {
            "time": shutil.which("time") or shutil.which("/usr/bin/time"),
            "strace": shutil.which("strace"),
            "perf": shutil.which("perf"),
            "gdbm_dump": shutil.which("gdbm_dump"),
            "gdbmtool": shutil.which("gdbmtool"),
        },
    }


def write_config(path: Path, man_root: Path) -> None:
    path.write_text(
        "\n".join(
            [
                f"MANDATORY_MANPATH {man_root}",
                f"MANDB_MAP {man_root} {man_root}",
                "DEFINE pager cat",
                "DEFINE cat cat",
                "",
            ]
        ),
        encoding="utf-8",
    )


def page_body(name: str, section: int, description: str, extra_names: list[str] | None = None) -> str:
    names = ", ".join([name, *(extra_names or [])])
    body_repeat = 14
    return (
        f'.TH {name.upper()} {section} "2026-12-24" "B001" "User Commands"\n'
        f".SH NAME\n"
        f"{names} \\- {description}\n"
        f".SH SYNOPSIS\n"
        f".B {name}\n"
        f"[\\fIOPTION\\fR]...\n"
        f".SH DESCRIPTION\n"
        f"{PARAGRAPH * body_repeat}\n"
        f".SH OPTIONS\n"
        f".TP\n"
        f".B \\-h\n"
        f"Show help for {name}.\n"
        f".SH SEE ALSO\n"
        f".BR related ({section})\n"
    )


def write_page(path: Path, content: str, compressed: bool) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = content.encode("utf-8")
    if compressed:
        with gzip.GzipFile(filename="", mode="wb", fileobj=path.open("wb"), mtime=0) as handle:
            handle.write(data)
    else:
        path.write_bytes(data)


def generate_corpus(
    root: Path,
    *,
    pages: int,
    compressed: bool,
    sections: list[int],
    prefix: str,
) -> dict[str, object]:
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    n_so = 2 if pages <= 300 else 40
    n_multi = 2 if pages <= 300 else 40
    n_unique = pages - n_so - n_multi
    files: list[str] = []
    unique_names: list[str] = []

    for i in range(n_unique):
        section = sections[i % len(sections)]
        name = f"{prefix}p{i:04d}"
        token = f"{prefix}uniq{i:04d}"
        suffix = f".{section}.gz" if compressed else f".{section}"
        rel = f"man{section}/{name}{suffix}"
        write_page(
            root / rel,
            page_body(name, section, f"synthetic command number {i} {token}"),
            compressed,
        )
        files.append(rel)
        unique_names.append(name)

    multi_names: list[tuple[str, str]] = []
    for i in range(n_multi):
        section = sections[i % len(sections)]
        name = f"{prefix}m{i:04d}"
        alias = f"{prefix}a{i:04d}"
        token = f"{prefix}multitok{i:04d}"
        suffix = f".{section}.gz" if compressed else f".{section}"
        rel = f"man{section}/{name}{suffix}"
        write_page(
            root / rel,
            page_body(name, section, f"multi name page {token}", extra_names=[alias]),
            compressed,
        )
        files.append(rel)
        multi_names.append((name, alias))

    so_names: list[str] = []
    for i in range(n_so):
        section = sections[i % len(sections)]
        target = unique_names[i]
        name = f"{prefix}s{i:04d}"
        suffix = f".{section}.gz" if compressed else f".{section}"
        rel = f"man{section}/{name}{suffix}"
        target_section = sections[i % len(sections)]
        write_page(root / rel, f".so man{target_section}/{target}.{target_section}\n", compressed)
        files.append(rel)
        so_names.append(name)

    total_bytes = sum((root / rel).stat().st_size for rel in files)
    uncompressed_sample = None
    sample = root / files[0]
    if compressed:
        with gzip.open(sample, "rb") as handle:
            uncompressed_sample = len(handle.read())
    else:
        uncompressed_sample = sample.stat().st_size

    return {
        "root": str(root),
        "pages": pages,
        "compressed": compressed,
        "sections": sections,
        "files": len(files),
        "bytes": total_bytes,
        "sample_uncompressed_bytes": uncompressed_sample,
        "unique_probe": unique_names[0],
        "unique_token": f"{prefix}uniq0000",
        "multi_name": multi_names[0][0],
        "multi_alias": multi_names[0][1],
        "so_name": so_names[0],
        "replace_relpath": files[0],
        "prefix": prefix,
    }


def remove_index_and_cats(man_root: Path) -> None:
    index = man_root / "index.db"
    if index.exists():
        index.unlink()
    for child in man_root.iterdir():
        if child.is_dir() and child.name.startswith("cat"):
            shutil.rmtree(child)


def copy_tree(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, copy_function=shutil.copy2)


def mandb_args(config: Path, man_root: Path, create: bool = False, debug: bool = False) -> list[str]:
    args = ["mandb", "-C", str(config), "-u"]
    if debug:
        args.append("-d")
    else:
        args.append("-q")
    if create:
        args.append("-c")
    args.append(str(man_root))
    return args


def time_mandb(
    config: Path,
    man_root: Path,
    *,
    create: bool = False,
    extra_env: dict[str, str] | None = None,
) -> dict[str, object]:
    args = mandb_args(config, man_root, create=create)
    start = time.perf_counter()
    proc = run_cmd(args, extra_env=extra_env)
    elapsed = time.perf_counter() - start
    return {
        "elapsed_s": elapsed,
        "exit": proc.returncode,
        "stderr": proc.stderr.strip(),
        "stdout": proc.stdout.strip(),
    }


def summarize(samples: list[float]) -> dict[str, object]:
    ordered = sorted(samples)
    return {
        "runs": len(samples),
        "samples_s": [round(value, 6) for value in samples],
        "min_s": round(ordered[0], 6),
        "median_s": round(statistics.median(ordered), 6),
        "max_s": round(ordered[-1], 6),
    }


def gdbm_stats(index_path: Path) -> dict[str, object]:
    stats: dict[str, object] = {
        "exists": index_path.is_file(),
        "bytes": index_path.stat().st_size if index_path.is_file() else 0,
        "file_type": None,
        "records": 0,
        "version": None,
        "sample": None,
    }
    if not index_path.is_file():
        return stats
    file_proc = run_cmd(["file", "-b", str(index_path)])
    stats["file_type"] = file_proc.stdout.strip()
    with dbm.gnu.open(str(index_path), "r") as db:
        keys = []
        key = db.firstkey()
        while key is not None:
            keys.append(key)
            key = db.nextkey(key)
        stats["records"] = len(keys)
        version_key = b"$version$\x00"
        if version_key in db:
            stats["version"] = db[version_key].split(b"\x00", 1)[0].decode("utf-8", "replace")
        for key in keys:
            if key != version_key:
                stats["sample"] = {
                    "key": key.split(b"\x00", 1)[0].decode("utf-8", "replace"),
                    "value": db[key].split(b"\x00", 1)[0].decode("utf-8", "replace"),
                }
                break
    return stats


def query(config: Path, man_root: Path, tool: str, name: str, local: bool = True) -> dict[str, object]:
    args = [tool]
    if local:
        args.extend(["-C", str(config), "-M", str(man_root), "-l"])
    args.append(name)
    proc = run_cmd(args)
    return {
        "tool": tool,
        "name": name,
        "isolated": local,
        "exit": proc.returncode,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
    }


def replace_page(man_root: Path, relpath: str, compressed: bool, prefix: str) -> None:
    target = man_root / relpath
    section = int(target.parent.name.replace("man", ""))
    new_name = f"{prefix}replaced"
    content = page_body(new_name, section, f"updated description {prefix}updatedtoken")
    fd, tmp_name = tempfile.mkstemp(prefix=".replace-", suffix=target.suffix, dir=target.parent)
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        write_page(tmp_path, content, compressed)
        os.replace(tmp_path, target)
    finally:
        if tmp_path.exists():
            tmp_path.unlink()


def overwrite_page_in_place(man_root: Path, relpath: str, compressed: bool, prefix: str) -> dict[str, int]:
    target = man_root / relpath
    section_dir = target.parent
    before = section_dir.stat().st_mtime_ns
    section = int(section_dir.name.replace("man", ""))
    content = page_body(f"{prefix}inplace", section, f"inplace description {prefix}inplacetoken")
    write_page(target, content, compressed)
    after = section_dir.stat().st_mtime_ns
    return {"dir_mtime_before_ns": before, "dir_mtime_after_ns": after}


def prepare_created(config: Path, man_root: Path) -> None:
    remove_index_and_cats(man_root)
    result = time_mandb(config, man_root, create=True)
    if result["exit"] != 0:
        raise RuntimeError(f"mandb create failed: {result}")


def scenario_times(
    work: Path,
    label: str,
    pages_src: Path,
    compressed: bool,
    prefix: str,
    replace_relpath: str,
) -> dict[str, object]:
    config = work / f"{label}.config"
    live = work / f"{label}-live"
    golden_pages = work / f"{label}-pages"
    golden_db = work / f"{label}-golden"
    copy_tree(pages_src, golden_pages)
    write_config(config, live)

    create_samples: list[float] = []
    rerun_samples: list[float] = []
    replace_samples: list[float] = []

    for _ in range(RUNS):
        copy_tree(golden_pages, live)
        write_config(config, live)
        result = time_mandb(config, live, create=True)
        if result["exit"] != 0:
            raise RuntimeError(f"{label} create failed: {result}")
        create_samples.append(float(result["elapsed_s"]))

    copy_tree(golden_pages, live)
    write_config(config, live)
    prepare_created(config, live)
    copy_tree(live, golden_db)

    for _ in range(RUNS):
        copy_tree(golden_db, live)
        write_config(config, live)
        result = time_mandb(config, live, create=False)
        if result["exit"] != 0:
            raise RuntimeError(f"{label} rerun failed: {result}")
        rerun_samples.append(float(result["elapsed_s"]))

    for _ in range(RUNS):
        copy_tree(golden_db, live)
        write_config(config, live)
        replace_page(live, replace_relpath, compressed, prefix)
        result = time_mandb(config, live, create=False)
        if result["exit"] != 0:
            raise RuntimeError(f"{label} replace failed: {result}")
        replace_samples.append(float(result["elapsed_s"]))

    copy_tree(golden_db, live)
    write_config(config, live)
    replace_page(live, replace_relpath, compressed, prefix)
    update = time_mandb(config, live, create=False)
    after_replace = query(config, live, "whatis", f"{prefix}replaced")
    after_replace_token = query(config, live, "apropos", f"{prefix}updatedtoken")

    return {
        "label": label,
        "create": summarize(create_samples),
        "rerun": summarize(rerun_samples),
        "replace": summarize(replace_samples),
        "replace_update_exit": update["exit"],
        "replace_whatis": after_replace,
        "replace_apropos": after_replace_token,
        "golden_index": gdbm_stats(golden_db / "index.db"),
    }


def seccomp_compare(work: Path, pages_src: Path, label: str) -> dict[str, object]:
    config = work / f"{label}-seccomp.config"
    live = work / f"{label}-seccomp-live"
    default_samples: list[float] = []
    disabled_samples: list[float] = []
    for _ in range(SECCOMP_RUNS):
        copy_tree(pages_src, live)
        write_config(config, live)
        result = time_mandb(config, live, create=True)
        if result["exit"] != 0:
            raise RuntimeError(f"seccomp default create failed: {result}")
        default_samples.append(float(result["elapsed_s"]))
    for _ in range(SECCOMP_RUNS):
        copy_tree(pages_src, live)
        write_config(config, live)
        result = time_mandb(config, live, create=True, extra_env={"MAN_DISABLE_SECCOMP": "1"})
        if result["exit"] != 0:
            raise RuntimeError(f"seccomp disabled create failed: {result}")
        disabled_samples.append(float(result["elapsed_s"]))
    default = summarize(default_samples)
    disabled = summarize(disabled_samples)
    ratio = None
    if disabled["median_s"]:
        ratio = round(float(default["median_s"]) / float(disabled["median_s"]), 3)
    return {"default": default, "disabled": disabled, "default_over_disabled": ratio}


def record_behavior(work: Path, meta: dict[str, object], pages_src: Path, compressed: bool) -> dict[str, object]:
    label = str(meta["prefix"])
    config = work / f"{label}-behavior.config"
    live = work / f"{label}-behavior-live"
    copy_tree(pages_src, live)
    write_config(config, live)
    create = time_mandb(config, live, create=True)
    stats = gdbm_stats(live / "index.db")
    unique = str(meta["unique_probe"])
    token = str(meta["unique_token"])
    alias = str(meta["multi_alias"])
    so_name = str(meta["so_name"])
    queries = {
        "whatis_unique": query(config, live, "whatis", unique),
        "apropos_token": query(config, live, "apropos", token),
        "whatis_alias": query(config, live, "whatis", alias),
        "whatis_so": query(config, live, "whatis", so_name),
        "default_whatis_unique": query(config, live, "whatis", unique, local=False),
        "default_apropos_token": query(config, live, "apropos", token, local=False),
    }

    stale_page = live / str(meta["replace_relpath"])
    original_whatis = query(config, live, "whatis", unique)
    write_page(
        stale_page,
        page_body(unique, int(stale_page.parent.name.replace("man", "")), f"stale edit {label}staletoken"),
        compressed,
    )
    stale_whatis = query(config, live, "whatis", unique)
    stale_apropos_old = query(config, live, "apropos", token)
    stale_apropos_new = query(config, live, "apropos", f"{label}staletoken")

    copy_tree(pages_src, live)
    write_config(config, live)
    prepare_created(config, live)
    hidden = live / "index.db.hidden"
    (live / "index.db").rename(hidden)
    missing_index = query(config, live, "whatis", unique)
    hidden.rename(live / "index.db")

    copy_tree(pages_src, live)
    write_config(config, live)
    prepare_created(config, live)
    in_place = overwrite_page_in_place(live, str(meta["replace_relpath"]), compressed, label)
    inplace_update = time_mandb(config, live, create=False)
    inplace_whatis = query(config, live, "whatis", unique)
    inplace_apropos = query(config, live, "apropos", f"{label}inplacetoken")

    copy_tree(pages_src, live)
    write_config(config, live)
    prepare_created(config, live)
    replace_page(live, str(meta["replace_relpath"]), compressed, label)
    rename_update = run_cmd(mandb_args(config, live)[:-1] + ["-d", str(live)])
    rename_whatis = query(config, live, "apropos", f"{label}updatedtoken")

    copy_tree(pages_src, live)
    write_config(config, live)
    prepare_created(config, live)
    replace_page(live, str(meta["replace_relpath"]), compressed, label)
    filename_update = run_cmd(
        [
            "mandb",
            "-C",
            str(config),
            "-u",
            "-f",
            str(live / str(meta["replace_relpath"])),
            str(live),
        ]
    )
    filename_apropos = query(config, live, "apropos", f"{label}updatedtoken")

    return {
        "create_exit": create["exit"],
        "index": stats,
        "queries": queries,
        "stale_after_edit": {
            "before": original_whatis,
            "after_whatis": stale_whatis,
            "apropos_old_token": stale_apropos_old,
            "apropos_new_token": stale_apropos_new,
        },
        "missing_index_whatis": missing_index,
        "inplace_overwrite": {
            "dir_mtime": in_place,
            "mandb_exit": inplace_update["exit"],
            "whatis": inplace_whatis,
            "apropos_new_token": inplace_apropos,
        },
        "rename_replace": {
            "mandb_debug_tail": "\n".join(rename_update.stderr.splitlines()[-12:]),
            "exit": rename_update.returncode,
            "apropos_new_token": rename_whatis,
        },
        "filename_update": {
            "exit": filename_update.returncode,
            "stdout": filename_update.stdout.strip(),
            "stderr": filename_update.stderr.strip(),
            "apropos_new_token": filename_apropos,
        },
    }


def profile_run(
    raw_dir: Path,
    config: Path,
    man_root: Path,
    label: str,
    extra_env: dict[str, str] | None = None,
) -> dict[str, object]:
    raw_dir.mkdir(parents=True, exist_ok=True)
    result: dict[str, object] = {"label": label}
    time_bin = "/usr/bin/time" if Path("/usr/bin/time").exists() else None
    if time_bin:
        time_out = raw_dir / f"{label}-time.txt"
        proc = subprocess.run(
            [time_bin, "-v", "-o", str(time_out), *mandb_args(config, man_root, create=True)],
            env=isolated_env(extra_env),
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        result["time_exit"] = proc.returncode
        result["time_v"] = time_out.read_text(encoding="utf-8", errors="replace") if time_out.exists() else ""
    if shutil.which("strace"):
        strace_out = raw_dir / f"{label}-strace-c.txt"
        proc = subprocess.run(
            ["strace", "-c", "-f", "-o", str(strace_out), *mandb_args(config, man_root, create=True)],
            env=isolated_env(extra_env),
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        result["strace_exit"] = proc.returncode
        result["strace_c"] = strace_out.read_text(encoding="utf-8", errors="replace") if strace_out.exists() else ""
        exec_out = raw_dir / f"{label}-strace-exec.txt"
        subprocess.run(
            [
                "strace",
                "-f",
                "-e",
                "trace=execve,execveat,clone,clone3,wait4,seccomp",
                "-o",
                str(exec_out),
                *mandb_args(config, man_root, create=True),
            ],
            env=isolated_env(extra_env),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        exec_text = exec_out.read_text(encoding="utf-8", errors="replace") if exec_out.exists() else ""
        result["clone_count"] = exec_text.count("clone(") + exec_text.count("clone3(")
        result["seccomp_count"] = exec_text.count("seccomp(")
        result["execve_count"] = exec_text.count("execve(") + exec_text.count("execveat(")
        result["wait4_count"] = exec_text.count("wait4(")
    debug = run_cmd(mandb_args(config, man_root, create=True, debug=True), extra_env=extra_env)
    debug_path = raw_dir / f"{label}-mandb-debug.txt"
    debug_path.write_text(debug.stderr, encoding="utf-8")
    result["debug_exit"] = debug.returncode
    result["debug_head"] = "\n".join(debug.stderr.splitlines()[:40])
    result["debug_tail"] = "\n".join(debug.stderr.splitlines()[-20:])
    if shutil.which("perf"):
        perf = subprocess.run(
            ["perf", "stat", "-d", *mandb_args(config, man_root, create=True)],
            env=isolated_env(extra_env),
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        result["perf_exit"] = perf.returncode
        result["perf_stderr"] = perf.stderr.strip()
    else:
        result["perf"] = "unavailable"
    return result


def microbench_scan_and_decompress(man_root: Path) -> dict[str, object]:
    files = [path for path in man_root.rglob("*") if path.is_file()]
    start = time.perf_counter()
    for path in files:
        path.stat()
    scan_s = time.perf_counter() - start

    gz_files = [path for path in files if path.suffix == ".gz"]
    start = time.perf_counter()
    total = 0
    for path in gz_files:
        with gzip.open(path, "rb") as handle:
            total += len(handle.read())
    decompress_s = time.perf_counter() - start

    start = time.perf_counter()
    parsed = 0
    for path in files[: min(50, len(files))]:
        proc = run_cmd(["lexgrog", str(path)])
        if proc.returncode == 0:
            parsed += 1
    lexgrog_s = time.perf_counter() - start
    return {
        "files": len(files),
        "scan_stat_s": round(scan_s, 6),
        "gzip_files": len(gz_files),
        "python_gzip_decompress_all_s": round(decompress_s, 6),
        "python_gzip_uncompressed_bytes": total,
        "lexgrog_first_n": min(50, len(files)),
        "lexgrog_ok": parsed,
        "lexgrog_first_n_s": round(lexgrog_s, 6),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the B001 mandb baseline")
    parser.add_argument(
        "--raw-dir",
        default="benchmarks/raw/b001",
        help="Ignored directory for raw logs and JSON results",
    )
    parser.add_argument("--keep-work", action="store_true", help="Keep the temporary work directory")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    raw_dir = (repo_root / args.raw_dir).resolve()
    raw_dir.mkdir(parents=True, exist_ok=True)

    hash_before = sha256_file(SYSTEM_INDEX)
    versions = collect_versions()
    work = Path(tempfile.mkdtemp(prefix="b001-"))
    results: dict[str, object] = {
        "system_index_sha256_before": hash_before,
        "versions": versions,
        "work_dir_kept": bool(args.keep_work),
        "corpora": {},
        "behavior": {},
        "timings": {},
        "seccomp": {},
        "profiles": {},
        "microbench": {},
    }

    try:
        small_plain = work / "small-plain"
        small_gz = work / "small-gz"
        large_gz = work / "large-gz"
        results["corpora"]["small_plain"] = generate_corpus(
            small_plain, pages=SMALL_PAGES, compressed=False, sections=[1], prefix="b001sp"
        )
        results["corpora"]["small_gz"] = generate_corpus(
            small_gz, pages=SMALL_PAGES, compressed=True, sections=[1], prefix="b001sg"
        )
        results["corpora"]["large_gz"] = generate_corpus(
            large_gz,
            pages=LARGE_PAGES,
            compressed=True,
            sections=[1, 2, 3, 4, 5, 6, 7, 8],
            prefix="b001lg",
        )

        results["behavior"]["small_plain"] = record_behavior(
            work, results["corpora"]["small_plain"], small_plain, False
        )
        results["behavior"]["small_gz"] = record_behavior(
            work, results["corpora"]["small_gz"], small_gz, True
        )
        results["behavior"]["large_gz"] = record_behavior(
            work, results["corpora"]["large_gz"], large_gz, True
        )

        results["timings"]["small_plain"] = scenario_times(
            work,
            "small-plain",
            small_plain,
            False,
            "b001sp",
            str(results["corpora"]["small_plain"]["replace_relpath"]),
        )
        results["timings"]["small_gz"] = scenario_times(
            work,
            "small-gz",
            small_gz,
            True,
            "b001sg",
            str(results["corpora"]["small_gz"]["replace_relpath"]),
        )
        results["timings"]["large_gz"] = scenario_times(
            work,
            "large-gz",
            large_gz,
            True,
            "b001lg",
            str(results["corpora"]["large_gz"]["replace_relpath"]),
        )

        results["seccomp"]["large_gz"] = seccomp_compare(work, large_gz, "large-gz")
        results["seccomp"]["small_plain"] = seccomp_compare(work, small_plain, "small-plain")
        results["seccomp"]["small_gz"] = seccomp_compare(work, small_gz, "small-gz")

        profile_jobs = [
            ("small-plain-default", small_plain, None),
            ("small-plain-noseccomp", small_plain, {"MAN_DISABLE_SECCOMP": "1"}),
            ("small-gz-default", small_gz, None),
            ("large-gz-default", large_gz, None),
            ("large-gz-noseccomp", large_gz, {"MAN_DISABLE_SECCOMP": "1"}),
        ]
        for label, pages, extra in profile_jobs:
            live = work / f"profile-{label}"
            config = work / f"profile-{label}.config"
            copy_tree(pages, live)
            write_config(config, live)
            results["profiles"][label] = profile_run(raw_dir, config, live, label, extra)

        results["microbench"]["large_gz"] = microbench_scan_and_decompress(large_gz)
        results["microbench"]["small_plain"] = microbench_scan_and_decompress(small_plain)
        results["microbench"]["small_gz"] = microbench_scan_and_decompress(small_gz)
    finally:
        hash_after = sha256_file(SYSTEM_INDEX)
        results["system_index_sha256_after"] = hash_after
        results["system_index_unchanged"] = hash_before == hash_after
        out = raw_dir / "results.json"
        out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps({k: results[k] for k in ("system_index_unchanged", "timings", "seccomp")}, indent=2))
        print(f"wrote {out}")
        if args.keep_work:
            print(f"kept work directory {work}")
        else:
            shutil.rmtree(work, ignore_errors=True)

    if not results["system_index_unchanged"]:
        print("system index hash changed", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
