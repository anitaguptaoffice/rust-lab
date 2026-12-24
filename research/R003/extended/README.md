# R003 follow-up and R004 · 2026-12-24

**Decision.** Stop the standalone Parallel clone. A narrow contribution to [rust-parallel](https://github.com/aaronriekenberg/rust-parallel) has a reproducible target. Start with explicit cancellation of running jobs on first failure, opt-in to preserve behavior. Test maintainers' interest before proposing compatibility aliases. GNU Parallel works today for the target workflow.

## Coverage

[453 decisions](coverage.csv) complete the [original pool](../pool.csv). [69 additional paired searches](search.csv) bring the total to 116 distinct formulas checked on GitHub and crates.io, plus git-flow outside the pool. The new upstream pass sampled 1,950 issue and pull request titles from 40 repositories. Titles suggest leads, not current status. The other 384 formulas were individually sorted by scope using packaging metadata. No paired searches are claimed for those rows.

- Scope filters in [filters.txt](filters.txt) are editorial. Rust tools already exist (rust), Apple workflows have lower priority for Linux (apple), and runtimes or system components (platform), libraries (library), servers (server) and provider or infrastructure integrations (service) have expensive compatibility surfaces.
- Domain-specific administration and inspection (domain), media operations (media), language ecosystems (ecosystem), interactive clients (interactive) and specialized utilities (niche) need stronger evidence of repeated cross-project use. These are reasons to defer, not adoption estimates.
- Of 69 searched entries, 46 have existing or adjacent approaches to compare, 19 lack enough evidence or a bounded scope and four point to specific upstream work. Examples include [Task watch rescans](https://github.com/go-task/task/issues/3133), [act matrix scheduling](https://github.com/nektos/act/pull/6292), [kcov overhead](https://github.com/SimonKagstrom/kcov/issues/506) and [Vale regression](https://github.com/vale-cli/vale/issues/1233). See [decision notes](decisions.txt). A library or partial port is not proof of CLI parity.
- Functional alternatives include [rumdl](https://github.com/rvben/rumdl) for markdownlint-cli, [viddy](https://github.com/sachaos/viddy) for watch and [rustic](https://github.com/rustic-rs/rustic) for restic. We used functional comparisons including Markdown linting, repeated command display, backup, task runners and GNU Parallel replacements. Full functional audits of all 500 were not performed.

## R004 · Parallel compatibility

Independent consumers:

- [hk invokes Bats with 16 jobs](https://github.com/jdx/hk/blob/d5896f339d1396405485a7c612f646ba6bf90e05/scripts/run-bats#L150) and maintains [a quoting wrapper](https://github.com/jdx/hk/blob/d5896f339d1396405485a7c612f646ba6bf90e05/scripts/bats-rush) for paths containing spaces or quotes.
- [docsets uses sequence numbers and immediate halt together](https://github.com/otsaloma/docsets/blob/ab29bdcad21e62a810ce702fadf5fec5e04a99e5/download.sh#L31). The consumer uses GNU Parallel. No migration request is implied.
- [rust-parallel issue 22](https://github.com/aaronriekenberg/rust-parallel/issues/22) requests cancellation of running processes. [Issue 98](https://github.com/aaronriekenberg/rust-parallel/issues/98) concerned starting extra jobs, which is a different behavior.

### Results on Linux x86-64

[Bats 1.14.0 runner](https://github.com/bats-core/bats-core/blob/v1.14.0/libexec/bats-core/bats-exec-suite#L314-L323), three test files, two slots. Success requires all three ordered TAP results. Abort uses a failing first test, delayed second test and queued third test. The delayed test writes a completion marker. [Observed rows](bats-results.txt) show started test IDs sorted for display. A nonzero exit alone cannot distinguish early rejection from a test failure.

| Runner | Simple paths | Spaces | Abort with spaces |
|---|---|---|---|
| Serial Bats | Pass | Pass | Only test 1 starts |
| GNU Parallel 20261122 | Pass | Pass | Tests 1 and 2 start, no delayed marker |
| rust-parallel 1.26.0 | No tests | No tests | Rejects --halt |
| rush 0.11.1 | Pass | No tests | Rejects --halt |
| Rust fixture adapter | Pass | Pass | Delayed marker written |
| rush fixture adapter | Pass | Pass | Delayed marker written |

Stock rust-parallel passes literal {#}. Stock rush splits the path. The [fixture adapter](fixture-adapter) adds sequence numbers via regex captures and splits controlled Bats flags for Rust, or quotes paths for rush. It maps halt to --exit-on-error or --stop-on-error respectively. This experiment covers synthetic input only. It is unsuitable for user commands.

### Isolating cancellation

[Direct experiment](abort_check.py) removes Bats and adapters. The failing job waits for a second worker to signal readiness before exiting 7. That worker sleeps one second and writes a file. A third job checks whether dispatch stopped.

| Command | Exit codes | Seconds (3 trials) | Worker finished at return | Worker finished after 1.2 s more | Third started |
|---|---|---|---|---|---|
| parallel -j 2 --halt now,fail=1 | 7,7,7 | 0.114 / 0.114 / 0.114 | 0/3 | 0/3 | 0/3 |
| rust-parallel -j 2 --exit-on-error | 1,1,1 | 1.015 / 1.015 / 1.015 | 3/3 | 3/3 | 0/3 |

This tests behavior, not throughput. Continued work finished before rust-parallel returned. There was no evidence of a detached writer after return in this test. Results do not establish behavior for arbitrary descendants or jobs that ignore termination.

## Development handoff

- Target a local patch against rust-parallel v1.26.0 on Linux. Preserve existing defaults and --exit-on-error. Add a separate opt-in immediate halt mode for the first failure.
- Stop dispatch, terminate only process groups owned by the runner, allow a bounded grace period, reap processes and preserve the first failing exit status. Avoid signaling the invoking shell. Verify queued work never starts and no delayed file appears after return. Include a control that must keep running.
- Add integration tests for spaces, interrupted jobs, ordered output and descendants. Reuse the barrier in abort_check.py. Keep timing diagnostic only. Report limitations for other platforms.
- Defer {#}, Bats argument expansion and broader GNU syntax to a separate change. A cancellation patch alone does not make Bats compatible. No external issue or upstream PR has been sent.

## Reproduce

Use Python 3.11+, Perl, Bash and the pinned releases on PATH. Versions used: [Bats](https://github.com/bats-core/bats-core/releases/tag/v1.14.0), [GNU Parallel](https://ftp.gnu.org/gnu/parallel/parallel-20261122.tar.bz2), [rust-parallel](https://github.com/aaronriekenberg/rust-parallel/releases/tag/v1.26.0), [rush](https://github.com/shenwei356/rush/releases/tag/v0.11.1). Only synthetic test files run. No package installation is performed by these scripts.

```sh
d=research/R003/extended
python3 "$d/coverage.py"
PATH="$PWD/$d:$PATH" python3 "$d/bats_check.py"
python3 "$d/abort_check.py"
```

For a fresh online sample, follow the [original collection procedure](../README.md) for index data, then run the following from the repository root. Keep the frozen pool for coverage checks. Search results can drift.

```sh
python3 research/R003/expand.py github
python3 research/R003/expand.py crates
python3 research/R003/expand.py upstream
python3 research/R003/expand.py join
```
