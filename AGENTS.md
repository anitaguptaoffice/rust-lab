# Rust Lab

Maintain the cloud development baseline and its smoke tests. Read README.md first. Work on the current request in a dedicated branch. Check existing changes before editing. Historical reports and archived branches do not constitute an active queue.

Use temporary directories for experiments. Keep products in independent repositories and upstream work in forks. Avoid adding product crates to this workspace.

This repository is public. Use synthetic fixtures. Keep credentials, private data, host-specific paths and local logs out of commits. Do not modify host databases.

Run ./scripts/check.sh for changes and validate affected scripts. Report commands, results and remaining limitations. Distinguish local checks, fresh hosted builds and actual agent tool calls.
