# Benchmark notes

`cargo run --release --locked -p lab-time -- COMMAND [ARG ...]` executes the command **five times** in the current directory. Use repeatable commands only. The child inherits standard streams. The first failure stops the run. Minimum, median and maximum wall times go to stderr and include process startup.

For comparisons, record host resources, tool versions, fixture generator and input size. Verify output equivalence first. Build before timing, use identical output destinations, and report cold and warm runs separately. Reset mutable fixtures between runs with a dedicated harness. Keep raw output in ignored benchmarks/raw/.

The `mandb` baseline is [B001](B001.md). Reproduce it with `./benchmarks/b001-run.sh`.
