# R003 · Everyday CLI opportunities

Snapshot taken 2026-12-24. [30 ranked investigations](ranking.md) · [500 packages](pool.csv) · [48 paired searches](search.csv)

**Decision.** Pause R002. Test one real consumer of parallel execution before building anything. No standalone rewrite has cleared the evidence threshold. The score orders questions worth answering. A one-point difference is immaterial.

## First experiments

1. **Bats running Bash tests in parallel.** The [usage guide](https://bats-core.readthedocs.io/en/stable/usage.html) allows compatible replacements. The [suite runner](https://github.com/bats-core/bats-core/blob/76427d91811320feb57b36edb6107ef6791af692/libexec/bats-core/bats-exec-suite#L318-L327) passes ordered output, concurrency, sequence substitution and optionally `--halt now,fail=1`. The [Rust runner](https://github.com/aaronriekenberg/rust-parallel/blob/92d268c3ae6f0b865f09e425201658ab2dfb1e76/src/command_line_args.rs) exposes `--exit-on-error` and ordered output. The halt spelling differs. Equivalent cancellation, quoting and placeholder behavior are unverified. [PR 1318](https://github.com/bats-core/bats-core/pull/1318) concerns moreutils, not rust-parallel. Run two tiny test files with spaces in their paths and deliberately invert completion order. Compare serial Bats, GNU Parallel and rust-parallel for TAP ordering, exit code and cancellation after the first failure. Drop the idea if a flag translation or a small upstream change suffices.
2. **Kubeconform cache sharing.** [Issue 380](https://github.com/yannh/kubeconform/issues/380) reports incomplete schema reads. Check current upstream status and compare isolated caches with a shared cache on local schemas. Prefer a focused upstream fix. [yamlly](https://pypi.org/project/yamlly-cli/) is adjacent. Neither a cache bug nor a missing name match establishes demand for a replacement.
3. **XCLogParser on Linux CI.** [The format](https://github.com/MobileNativeFoundation/XCLogParser/blob/master/docs/Xcactivitylog%20Format.md) and [a version mismatch](https://github.com/MobileNativeFoundation/XCLogParser/issues/261) define a test. Compare time and peak memory to extract build phases from synthetic SLF records. Require permitted cross-version fixtures and a real Linux consumer before investing. Plain text [xclog](https://github.com/xbase-lab/xclog) and [fallout](https://github.com/Codezerker/fallout) target another input format.

## Screening and limits

- [Homebrew requested installs](https://formulae.brew.sh/analytics/install-on-request/365d/) for the year ending 2026-12-24 were joined to [formula metadata](https://formulae.brew.sh/api/formula.json). We kept 7,196 enabled exact-name formulas with executables and no @ suffix or infix, then took the 500 largest counts. These are events, including repeat installs and automation. The pool includes non-developer utilities. Apple workflows are overrepresented.
- [Debian popcon](https://popcon.debian.org/by_inst) provided 339 same-name rows and Arch [core](https://geo.mirror.pkgbuild.com/core/os/x86_64/core.db) and [extra](https://geo.mirror.pkgbuild.com/extra/os/x86_64/extra.db) matched 332. Package names can refer to different tools. Missing values are unknown. Do not aggregate across systems. 18 upstream URLs matched the first 100 GitHub repositories per topic query (cli above 5,000 stars and continuous-integration above 1,000). 81 formulas list Rust as a build dependency, a weak signal. The curated leads match executable names against [this small table](https://github.com/sts10/rust-command-line-utilities). None of these indicators proves a rewrite exists.
- We selected 47 of the 500 for paired searches, favoring build, test, formatting and CI work with a concrete input/output boundary. Added git-flow as a control outside the pool. The other 453 have only metadata checks. GitHub query: NAME language:Rust fork:false sorted by stars. crates.io query: NAME. Up to ten results per source in [search.csv](search.csv). For 43 upstream repositories, sampled 50 recent issue/PR titles each for performance and Rust keywords. This is a discovery filter. It does not establish roadmap status. No source build, runtime equivalence or representative user-frequency survey was performed.
- Six double-zero searches: xclogparser, xcresultparser, kubeconform, xctesthtmlreport, gomplate and sourcekitten. Functional searches matter. For example, searching xcresult finds [xcresult-json](https://github.com/Malinskiy/xcresult-json) and xcodebuild finds xclog. Additional queries included xcactivitylog, bats shell, kubernetes manifest validator and kubernetes logs tail.
- The editorial sample excludes 18 entries. Direct or adjacent projects to inspect first include [rust-parallel](https://github.com/aaronriekenberg/rust-parallel), [sccache](https://github.com/mozilla/sccache), [tokei](https://github.com/XAMPPRocky/tokei), [jrsonnet](https://github.com/deltarocks/jrsonnet), [delta](https://github.com/dandavison/delta), [workflint](https://github.com/stokehold/workflint), [xgr](https://crates.io/crates/xgr), [numi](https://crates.io/crates/numi), [rshellcheck](https://crates.io/crates/rshellcheck), [yamllint-rs](https://crates.io/crates/yamllint-rs), [automake-rs](https://crates.io/crates/automake-rs), [filter-repo-rs](https://github.com/Cactusinhand/filter-repo-rs), [radolint](https://github.com/DevanshChoubey/radolint), [urchin](https://github.com/thesayyn/urchin), [grpcurl-rs](https://crates.io/crates/grpcurl-rs), [cfn-fast-rs](https://github.com/Ginn1512/cfn-fast-rs), [korq](https://github.com/vertexclique/korq) and [git_flow](https://crates.io/crates/git_flow). These leads have not all been assessed for maintenance or parity.

## Scoring and reproduction

Reach gets 1–5 points using thresholds of 30k, 60k, 120k and 250k requested installs. The four digits in assessment.tsv are hypotheses on a 1–5 scale: workflow frequency (occasional to every build), apparent Rust gap (direct equivalent to no close lead), Rust benefit (little to substantial), feasibility (large ecosystem to small bounded experiment). Weights in order including reach are 25%, 20%, 25%, 20%, 10%. Evaluate evidence and route before the score. A high gap score can reflect missing information.

From the repository root, rebuild the report offline with `python3 research/R003/rank.py`. To refresh public data, use a fresh checkout with Python 3.11+, curl and authenticated gh:

```sh
python3 research/R003/collect.py
python3 research/R003/probe.py github
python3 research/R003/probe.py crates
python3 research/R003/upstream.py
python3 research/R003/collect.py
python3 research/R003/rank.py
```

The first collection fetches package and topic indexes. The second joins the completed searches. Responses are cached in ignored .local/r003/. Re-run failed probes before ranking. Refreshes change the snapshot. Review the sample and update the editorial ratings manually.
