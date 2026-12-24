# Rust CLI template

Use [this GitHub template](https://github.com/anitaguptaoffice/rust-lab/generate) to create a separate repository for each Rust CLI. The starter compiles before initialization. It does not require a lab workspace, shared snapshot or GitHub Actions.

**Grok Bot** — Start with [BOOTSTRAP.md](BOOTSTRAP.md) to create a project and provision its Personal Cursor environment.

## Create a project

Choose **Use this template** or run the following with GitHub CLI. Replace `my-tool` with the project name. The example creates a private repository.

```sh
gh repo create my-tool --template anitaguptaoffice/rust-lab --private --clone
cd my-tool
./scripts/init-project.sh my-tool
./scripts/check.sh
git add Cargo.toml Cargo.lock README.md
if test -f .cursor/environment.json; then git add .cursor/environment.json; fi
git commit -m "Initialize my-tool"
git push
```

Run initialization in the new repository before editing its files. It names the crate and optional Cursor environment and removes these template instructions. Use a lowercase name beginning with a letter, with digits, underscores and hyphens allowed. Repeating the same name leaves files alone. Requires Bash, Python 3 and Cargo.

Template maintainers can run `python3 scripts/check-template.py` before publishing changes. Run `python3 -I scripts/check-environment.py` for offline API simulations. The template check initializes temporary copies with and without Cursor configuration and runs the starter offline.

<!-- project-readme -->
## Development

Use the [pinned toolchain](rust-toolchain.toml) with rustfmt and Clippy. From the repository root:

```sh
./scripts/check.sh
cargo build --release --locked
cargo run --locked
```

The check script runs formatting checks, Clippy and tests. Commit Cargo.lock with dependency changes. Publishing is disabled by default.

## Cloud setup

For Grok Bot provisioning or recovery, follow [BOOTSTRAP.md](BOOTSTRAP.md) from the launcher.

Use the same [install script](scripts/setup-env.sh) on disposable Ubuntu or Debian development machines. Run it from the new repository after pushing the initialization commit to its default branch.

```sh
./scripts/setup-env.sh
```

It installs system tools, prepares the pinned Rust toolchain, fetches locked dependencies and builds the workspace. It needs network access during setup and root or passwordless sudo to install missing system packages. Skip installation on machines that already meet the requirements.

| Platform | Configuration |
| --- | --- |
| [OpenAI Codex Cloud](https://learn.chatgpt.com/docs/environments/cloud-environments) | Select the new repository in Create environment. Ask Codex to run the command above at the repository root during installation. Verify the development commands in a fresh task and publish the environment for reuse. |
| [Cursor Cloud Agents](https://docs.grok.com/build/agents-window/cloud-agent/configuration-in-code) | Select the repository's `.cursor/environment.json` as the environment configuration. It runs the same install command. |
| Other Linux runners | Run the install command once, then run the development checks whenever the code changes. |

No startup service is required. Keep secrets and network settings in each platform's environment settings. After a toolchain or dependency change, rerun setup if the environment reuses cached files. For offline work, verify the cache with `cargo build --offline --locked`.

[AGENTS.md](AGENTS.md) and [project skills](.agents/skills/) are shared. Codex Cloud setup uses the install command above and requires no repository-level `.codex/` directory. The `.cursor/` directory contains only Cursor integration files. It can be removed from a Codex-only project, even before initialization.

## Optional migration tooling

With Node.js 18+ and npm available, setup attempts to install rust-anything 6.4.0 if missing. By default, a missing or incompatible migration tool produces a warning and the Rust build continues. Set `RUST_ANYTHING=0` to skip or `RUST_ANYTHING=1` to require it. If installed under the user prefix, include `$HOME/.local/bin` in PATH. Check with `rust-anything --version`.

The [workflow](.agents/skills/rust-anything/SKILL.md) is from [v6.4.0](https://github.com/erkamyaman/rust-anything/tree/v6.4.0/skills/rust-anything) under the [upstream MIT license](.agents/skills/rust-anything/LICENSE). The Cursor MCP entry in `.cursor/mcp.json` is for compatible clients. Hosted MCP availability requires an actual agent tool call. Use the CLI when needed.
