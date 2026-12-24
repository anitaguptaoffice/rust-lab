# Everyday CLI shortlist

These are proposed experiments. Validate demand and existing solutions before implementing anything.

## 1. Resume a batch after its inputs change

A formatter, converter or validator runs once per file. Yesterday's run failed halfway. Today the file list has changed. Which jobs actually need to run?

[GNU Parallel](https://www.gnu.org/software/parallel/parallel.pdf#page=31) documents a sequence-number constraint for resuming jobs. Compare its supported usage with [rust-parallel](https://github.com/aaronriekenberg/rust-parallel), [rush](https://github.com/shenwei356/rush), [mise task caching](https://mise.jdx.dev/tasks/caching.html) and a simple shell loop. Distinguish replaying an old job log from processing today's inputs.

### R002 experiment

Use a deterministic local command with one declared input and output per job. Log each execution separately. Limit concurrency to two. Use temporary paths including spaces. Reset to the same baseline before each independent case.

| Case | Expected work for a content-aware runner |
| --- | --- |
| Clean run on A, B, C | Run all three. Measure setup overhead against a shell loop. |
| A and C succeeded, B failed once. Retry C, A, B, D. | Run B and D. Never silently skip D. |
| All succeeded. Edit B in place, preserving size and mtime. | Run B only. |
| All succeeded. Delete C's output. | Restore or rerun C only. |
| All succeeded. Change a declared command option affecting output. | Refresh all affected outputs. |
| Interrupt after A completes, while B is running. | Keep A. Treat incomplete outputs as unfinished. |

Compare final output bytes with a clean run. Keep failure injection separate from command arguments. Do not expect tools to infer undeclared dependencies. Exclude non-repeatable side effects from automatic retries. Treat documented unsupported scenarios as limitations, not bugs.

Drop the standalone project if a short existing configuration solves the cases reliably. A possible Rust contribution is a streaming file runner with explicit inputs and outputs and an explanation for every skip.

## 2. Explain why two shells resolve different executables

Compare the same command in a project shell and a clean shell. Use synthetic PATH entries, a symlink, a shell function and a version-manager shim. Compare shell built-ins and [mise which](https://mise.jdx.dev/cli/which.html). Can a user identify the first difference without dumping environment variables? A child process needs shell cooperation to observe aliases and functions.

## 3. Trace a local port to a worktree

Start two local test servers from separate temporary Git worktrees. Given a listening port, identify the owning process, project and branch without stopping anything. Compare lsof, ss, [portless](https://portless.sh/commands) and [portool](https://docs.rs/portool/latest/portool/). Include a server launched outside a port manager. Report unknown ownership when metadata is unavailable.
