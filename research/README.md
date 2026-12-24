# Selecting everyday developer CLIs

Prioritize frequent shell, build, test and local development tasks. Look for evidence of repeated manual steps, incorrect results or wasted work. Package installs and repository stars alone cannot establish frequency.

Compare a standard shell command, the closest Rust tool and a practical workaround. Measure user-visible outcomes such as wrong results, commands repeated, time to diagnose or setup required. Include at least one input where the simple solution wins. Prefer a small upstream change when it solves the same problem.

## Candidate checklist

1. Identify actual users and workflows. Cite package dependencies, installation data or public CI consumers and state what each metric measures.
2. Link a concrete issue or reproducible example. Separate measured costs from suspected causes.
3. Search GitHub, crates.io and upstream plans. Record the search date, queries, closest alternatives and missing behavior. A search with no hits cannot establish uniqueness.
4. Define one useful compatible operation, its inputs, outputs and a failure case. Identify the reference version and any licensing constraints.
5. Explain why Rust could help and compare with improving the existing tool. Include a reason to abandon the idea.
