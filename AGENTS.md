# Working on this Rust project

- For project creation or environment provisioning, read [rust-project-bootstrap](.agents/skills/rust-project-bootstrap/SKILL.md) first. Run provisioning from the launcher only.
- Read README.md and check the Git remotes, branch and local changes before editing. Keep the work scoped to the request.
- In a new copy whose package is still named `rust-starter`, follow the initialization instructions once with the intended package name. Leave the source template itself uninitialized.
- For local Codex setup run `./scripts/setup-env.sh --local` from the root. Skip setup on prepared checkouts.
- On a fresh cloud VM, run `./scripts/setup-env.sh` from the repository root during installation. Skip system provisioning for routine tasks on a prepared machine.
- Shared project skills live in `.agents/skills/`. For migration work, use the rust-anything CLI if MCP tools are unavailable. Do not assume that one provider's MCP settings apply to another.
- Use the pinned toolchain. Keep Cargo.lock current and prefer small changes with regression tests.
- Run `./scripts/check.sh` and `cargo build --release --locked` before delivery. Report results and any unverified platform or cloud behavior.
- Use temporary directories for experiments. Keep credentials, private data, local paths and raw logs out of commits.
- Follow the repository owner's instructions for publishing, pushing branches and merging changes.
