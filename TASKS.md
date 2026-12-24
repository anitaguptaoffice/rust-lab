# Task queue

## R003 · CLI screening complete

[Follow-up](research/R003/extended/README.md) covers the remaining 453 entries. Overall, 116 of 500 received paired searches. The other 384 have scope decisions. See the [first survey](research/R003/README.md) for the original ranking.

## R004 · Bats parallel backend compatibility · Complete

[Observed behavior and development scope](research/R003/extended/README.md#development-handoff). GNU Parallel passes. A narrow rust-parallel cancellation patch is proposed. No new scheduler or upstream submission is approved.

<a id="r002"></a>
## R002 · Everyday developer CLI workflows · Paused after R003

Start with [resuming parallel work after inputs change](research/cli-shortlist.md). Work on branch `research/R002`. Read the [selection criteria](research/README.md).

1. Find two independent public examples of the workflow. Record what people actually repeat and what fails.
2. Run the shortlist experiment with pinned tool versions in a temporary directory. Commit a reproducible harness under `benchmarks/R002/`. Record unsupported modes and unavailable tools separately.
3. Report actual and expected job IDs, redundant runs, incorrect skips, setup steps and limitations in `research/R002.md`. Include the simplest existing solution.
4. Recommend using an existing tool, contributing upstream or building a small Rust prototype. If the first idea fails the selection criteria, assess the next idea before proposing a prototype. Update this entry and stop at review.

## Earlier research

The following tasks track the original system-tool investigation. Keep P001 on hold. No follow-up benchmarks for genhtml or diffoscope are queued.

## R001 · Find a viable Rust rewrite · Done

Compare mandb, LCOV genhtml and diffoscope. These are leads only. Follow the [research checklist](research/README.md) for each candidate.

Deliver one report in research/R001.md with a comparison table, source links, one proposed compatibility test per candidate and a recommendation. Explain what would change the ranking. Reject all three if the evidence is weak. Update this entry with the outcome and stop before implementation.

Outcome: keep mandb as the only B001 candidate and stop before implementation. Isolated man-db 2.12.0 measurements on 242 synthetic pages: first create median 1.074 s, unchanged rerun 0.007 s, one replaced page 1.064 s. Stock whatis/apropos read the fixture GDBM index. Inspected Rust mandb-like projects do not write that index. genhtml and diffoscope local runs are unverified because those tools were not installed. See [research/R001.md](research/R001.md).

## B001 · Establish a baseline · Waiting for R001

For the selected candidate, pin an upstream version, generate a small and a large fixture, and record reference behavior and timings under benchmarks/. Identify the dominant cost before choosing a Rust implementation strategy.

## P001 · Prototype a compatible subset · Waiting for B001

Implement the smallest useful operation in projects/. Compare exit status and observable outputs against the pinned reference. Document unsupported cases and benchmark both versions on identical fixtures.
