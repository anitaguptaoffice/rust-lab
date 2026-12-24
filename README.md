# Rust Lab

A workspace for testing whether existing command-line tools would benefit from a compatible Rust implementation. Start with the [task queue](TASKS.md). No rewrite has been selected yet.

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
