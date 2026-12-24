# Rust Lab

A Rust development baseline for Cursor Cloud Agents on Ubuntu. This workspace uses a small [timing CLI](tools/lab-time/README.md) to exercise the toolchain. Keep standalone products in their own repositories and use forks for upstream contributions.

## Verify a checkout

With the [pinned Rust toolchain](rust-toolchain.toml), rustfmt and Clippy installed, run:

```sh
./scripts/check.sh
cargo run --release --locked -p lab-time -- rustc --version
```

The checks cover formatting, Clippy and workspace tests. The second command runs the compiler version query five times.

## Cloud setup

[Environment configuration](.cursor/environment.json) runs from the repository root. On a fresh Ubuntu or Debian development VM, run `./scripts/setup-env.sh` to install build and measurement tools. It may use passwordless sudo, rustup and global npm installation. Node.js 18+ and npm are required for the lab's Rust migration tooling. Skip setup on workstations that already have the required Rust components.

The [rust-anything workflow](.cursor/skills/rust-anything/SKILL.md) comes from [v6.4.0](https://github.com/erkamyaman/rust-anything/tree/v6.4.0/skills/rust-anything) under the [upstream MIT license](.cursor/skills/rust-anything/LICENSE). The bootstrap leaves user-level Cursor settings alone. The [project MCP configuration](.cursor/mcp.json) is for clients that read it. Verify hosted MCP availability with an actual tool call. CLI diagnostics alone cannot establish that the agent loaded it.

## Start a project

Create a separate Git repository with its own Cargo manifest, lockfile, checks and cloud environment. Reuse the toolchain and checks where they fit. Keep lab fixtures, the lab lockfile and [archived investigations](docs/history.md) here. Verify a fresh checkout before relying on the new environment.
