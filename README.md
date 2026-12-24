# Rust Lab

Rust Lab explores command-line tools developers reach for during everyday work. We start with a repeated task, reproduce the friction with existing tools and measure whether a small Rust program would improve the workflow.

Start with [R002 in the task queue](TASKS.md#r002). The [shortlist](research/cli-shortlist.md) covers resumable batch commands, executable resolution and local development ports. These are research questions, not implemented commands.

## Quick start

Use stable Rust with Cargo, rustfmt and Clippy. Run from the repository root.

On a fresh Ubuntu or Debian machine, or in a Cloud Agent, run `./scripts/setup-env.sh` first. It installs the pinned toolchain, benchmark tools and the `rust-anything` CLI. Then `rust-anything doctor` reports remaining optional runtimes.

```sh
./scripts/setup-env.sh
./scripts/check.sh
cargo run --release --locked -p lab-time -- rustc --version
rust-anything doctor
```

`./scripts/check.sh` checks formatting, lints and tests. The `lab-time` command demonstrates [lab-time](benchmarks/README.md), which runs its command five times.

## Layout

- [research](research/README.md) contains selection criteria and evidence.
- [projects](projects/README.md) holds independent prototypes.
- [benchmarks](benchmarks/README.md) describes reproducible comparisons.
- [AGENTS.md](AGENTS.md) explains how to resume work across sessions.
