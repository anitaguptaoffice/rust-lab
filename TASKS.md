# Task queue

## R001 · Find a viable Rust rewrite · Done

Compare mandb, LCOV genhtml and diffoscope. These are leads only. Follow the [research checklist](research/README.md) for each candidate.

Deliver one report in research/R001.md with a comparison table, source links, one proposed compatibility test per candidate and a recommendation. Explain what would change the ranking. Reject all three if the evidence is weak. Update this entry with the outcome and stop before implementation.

Outcome: keep mandb as the only B001 candidate and stop before implementation. Isolated man-db 2.12.0 measurements on 242 synthetic pages: first create median 1.074 s, unchanged rerun 0.007 s, one replaced page 1.064 s. Stock whatis/apropos read the fixture GDBM index. Inspected Rust mandb-like projects do not write that index. genhtml and diffoscope local runs are unverified because those tools were not installed. See [research/R001.md](research/R001.md).

## B001 · Establish a baseline · Waiting for R001

For the selected candidate, pin an upstream version, generate a small and a large fixture, and record reference behavior and timings under benchmarks/. Identify the dominant cost before choosing a Rust implementation strategy.

## P001 · Prototype a compatible subset · Waiting for B001

Implement the smallest useful operation in projects/. Compare exit status and observable outputs against the pinned reference. Document unsupported cases and benchmark both versions on identical fixtures.
