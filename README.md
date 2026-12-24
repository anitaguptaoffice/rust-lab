# Rust Lab

Rust Lab explores command-line tools developers reach for during everyday work. We start with a repeated task, reproduce the friction with existing tools and measure whether a small Rust program would improve the workflow.

See the [completed screening and parallel execution tests](research/R003/extended/README.md), [CLI opportunity survey](research/R003/README.md), [30 ranked investigations](research/R003/ranking.md) and [task queue](TASKS.md). No standalone rewrite has been selected.

## Quick start

Use stable Rust with Cargo, rustfmt and Clippy. Run from the repository root.

```sh
./scripts/check.sh
cargo run --release --locked -p lab-time -- rustc --version
```

The first command checks formatting, lints and tests. The second demonstrates [lab-time](benchmarks/README.md), which runs its command five times.

## Layout

- [research](research/README.md) contains selection criteria and evidence.
- [projects](projects/README.md) holds independent prototypes.
- [benchmarks](benchmarks/README.md) describes reproducible comparisons.
- [AGENTS.md](AGENTS.md) explains how to resume work across sessions.
