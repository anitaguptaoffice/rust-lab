# Rust CLI template

Use [this GitHub template](https://github.com/anitaguptaoffice/rust-lab/generate) to create a separate repository for each Rust CLI. The starter compiles before initialization. It does not require a lab workspace, shared snapshot or GitHub Actions.

## Create a project

Choose **Use this template** or run the following with GitHub CLI. Replace `my-tool` with the project name. The example creates a private repository.

```sh
gh repo create my-tool --template anitaguptaoffice/rust-lab --private --clone
cd my-tool
./scripts/init-project.sh my-tool
./scripts/check.sh
git add Cargo.toml Cargo.lock .cursor/environment.json README.md
git commit -m "Initialize my-tool"
git push
```

Run initialization in the new repository before editing its files. It names the crate and cloud configuration and removes these template instructions. Use a lowercase name beginning with a letter, with digits, underscores and hyphens allowed. Repeating the same name leaves files alone. Requires Bash, Python 3 and Cargo.

<!-- project-readme -->
## Development

Use the [pinned toolchain](rust-toolchain.toml) with rustfmt and Clippy. From the repository root:

```sh
./scripts/check.sh
cargo build --release --locked
cargo run --locked
```

The check script runs formatting checks, Clippy and tests. Commit Cargo.lock with dependency changes. Publishing is disabled by default.

## Cursor Cloud Agents

Create a Personal Ubuntu environment for this repository after the initialization commit reaches its default branch. Select this repository's [environment file](.cursor/environment.json) as the configuration source. The install command runs [setup-env.sh](scripts/setup-env.sh) from the repository root. Verify a fresh agent with the commands above. Configure project secrets in the dashboard only when needed.

Setup targets disposable Ubuntu or Debian development machines with root or passwordless sudo. It installs system tools, uses rustup and builds locked dependencies. Local machines with the required Rust components can skip setup.

## Optional migration tooling

With Node.js 18+ and npm available, setup installs rust-anything 6.4.0 if missing. Set `RUST_ANYTHING=0` to skip or `RUST_ANYTHING=1` to require it. If installed under the user prefix, include `$HOME/.local/bin` in PATH. Check with `rust-anything --version`.

The [workflow](.cursor/skills/rust-anything/SKILL.md) is from [v6.4.0](https://github.com/erkamyaman/rust-anything/tree/v6.4.0/skills/rust-anything) under the [upstream MIT license](.cursor/skills/rust-anything/LICENSE). The [project MCP entry](.cursor/mcp.json) is for compatible clients. Hosted MCP availability requires an actual agent tool call. Use the CLI when needed.
