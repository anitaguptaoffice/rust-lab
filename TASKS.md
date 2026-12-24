# Task queue

## R001 · Find a viable Rust rewrite · Ready

Compare mandb, LCOV genhtml and diffoscope. These are leads only. Follow the [research checklist](research/README.md) for each candidate.

Deliver one report in research/R001.md with a comparison table, source links, one proposed compatibility test per candidate and a recommendation. Explain what would change the ranking. Reject all three if the evidence is weak. Update this entry with the outcome and stop before implementation.

## B001 · Establish a baseline · Waiting for R001

For the selected candidate, pin an upstream version, generate a small and a large fixture, and record reference behavior and timings under benchmarks/. Identify the dominant cost before choosing a Rust implementation strategy.

## P001 · Prototype a compatible subset · Waiting for B001

Implement the smallest useful operation in projects/. Compare exit status and observable outputs against the pinned reference. Document unsupported cases and benchmark both versions on identical fixtures.
