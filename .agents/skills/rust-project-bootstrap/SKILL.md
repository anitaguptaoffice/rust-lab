---
name: rust-project-bootstrap
description: Create a Rust CLI repository from anitaguptaoffice/rust-lab or provision and verify its Cursor Personal or Codex Cloud environment. Use for initial setup and recovery, not routine coding.
---

# Bootstrap a Rust CLI

Read this file from the trusted source template before initializing the target. The target drops this skill during initialization. Keep the template checkout separate from the new project. Never pass launcher credentials to a project VM.

## 1. Prepare the target

- Resolve the GitHub owner and project name from the request and authenticated account. Check GitHub access before treating a missing repository as new. Never initialize the source template.
- For a new project follow [Create a project](https://github.com/anitaguptaoffice/rust-lab#create-a-project) in the template README. Default to private. If the launcher lacks Rust, prepare a disposable Linux checkout using ./scripts/setup-env.sh for the checks. Keep API credentials out of that step.
- On resume, verify the target remote and default branch. Skip completed steps and preserve edits. Confirm the pushed default branch contains the initialized package and executable `scripts/setup-env.sh`. For Cursor also verify `.cursor/environment.json` invokes that script. Record the commit.
- For local Codex setup, run `./scripts/setup-env.sh --local` and the checks in the project README and stop. For Codex Cloud follow the section below and stop. For Cursor continue to section 2.

### Codex Cloud

In [Create environment](https://learn.chatgpt.com/docs/environments/cloud-environments), select the target repository. Set the install script to `./scripts/setup-env.sh` from its root. This CLI needs no startup service. Check the setup report, save and publish, then verify the pinned toolchain, `./scripts/check.sh` and `cargo build --release --locked` in a fresh task. If publication requires the owner, report that step as pending. After installation changes, update and republish the environment.

## 2. Provision before launching a development agent

Use the Bot vault entry `GROK_BUILD_API_KEY` with access to the target repository. If unavailable, request access through the secure form. Never request plaintext in chat. GitHub access and Cloud Agents API access are separate.

If the vault supports scoped process injection, bind the secret only to the following command in a trusted rust-lab checkout. Replace OWNER/REPO with the generated project's full name.

```sh
python3 -I .agents/skills/rust-project-bootstrap/scripts/cursor-environment.py OWNER/REPO --create
```

Omit `--create` for a read-only check. The command lists first and returns an environment ID on creation or reuse. It never updates or deletes environments.

If the vault only supports authenticated HTTP requests, use its secret binding for Bearer authentication against the [Environments API](https://docs.grok.com/build/agents-window/cloud-agent/api/endpoints) directly. No dashboard login is needed.

1. GET `https://api.cursor.com/v1/environments?owner=personal&repo=github.com/OWNER/REPO`. Follow every `nextCursor` using `cursor` with the same filters. Reuse a single personal, single-repository match with the correct repoFile URL and path `.cursor/environment.json`. Stop on conflicting single-repository configurations. Leave Team and multi-repository environments alone.
2. Only if absent, POST to `https://api.cursor.com/v1/environments` with the following body after substitution. The default repoFile path is `.cursor/environment.json`.

```json
{
  "owner": "personal",
  "name": "REPO",
  "repos": [{"url": "https://github.com/OWNER/REPO"}],
  "repoFile": {"url": "https://github.com/OWNER/REPO"}
}
```

3. Verify the returned owner, repository and repoFile. On timeout or conflict, list again before any retry. On access errors check vault authorization and repository visibility. Never create a second repository to work around an access error.

## 3. Verify a fresh run

A saved environment can exist before its first successful [Build](https://docs.grok.com/build/agents-window/cloud-agent/builds). Use the same vault binding to GET `https://api.cursor.com/v1/environments/{id}/builds`. Check for a successful non-draft Build for this configuration. While one is IN_PROGRESS, poll at increasing intervals for up to ten minutes. If no Build exists, recheck before requesting a single non-draft Build through the documented API. Never retry an ambiguous POST automatically. On failure, timeout or missing access, report the status and last Build ID without launching a fallback task.

After success, start one fresh verification task for the target, ask it to call `environment-info`, and compare the environment ID and Build ID with the target. Verify Ubuntu via `/etc/os-release` if requested. Run `./scripts/check.sh` and `cargo build --release --locked` on the expected commit.

Report the repository URL, commit, environment ID, Build ID and check results. If the agent reports `defaultImageFallback`, no finished build, or an unverifiable environment, report provisioning as pending even if Cargo passed. Check build logs or status before retrying. Avoid repeated paid launches. Start feature work only when requested.
