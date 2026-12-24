# R003 · 30 workflows to compare

Research priority only. See [method and exclusions](README.md). Ratings are reach / frequency / gap / Rust benefit / feasibility.

| Rank | Tool | Requests | Ratings | Score | Route | Experiment or reason to wait |
|---:|---|---:|---|---:|---|---|
| 1 | [bats-core](https://github.com/bats-core/bats-core) | 123,565 | 4/4/4/4/5 | 82 | Test | Bash test fan-out without GNU Parallel. Compare a tiny adapter to an upstream flag alias before writing a runner. [Lead](https://github.com/bats-core/bats-core/pull/1318) |
| 2 | [kubeconform](https://github.com/yannh/kubeconform) | 263,408 | 5/4/4/3/4 | 81 | Upstream | Validate local schema cache behavior across concurrent CI jobs. An atomic writer patch may solve the whole problem. [Lead](https://github.com/yannh/kubeconform/issues/380) |
| 3 | [xclogparser](https://github.com/MobileNativeFoundation/XCLogParser) | 220,071 | 4/4/5/4/2 | 81 | Test | Extract a build timeline on Linux. Require shareable logs from multiple Xcode versions before starting. [Lead](https://github.com/MobileNativeFoundation/XCLogParser/issues/261) |
| 4 | [xcbeautify](https://github.com/cpisciotta/xcbeautify) | 815,077 | 5/5/2/4/3 | 77 | Compare | Check streamed diagnostics against xclog and xcsift before considering a formatter. [Lead](https://github.com/xbase-lab/xclog) |
| 5 | [swiftlint](https://github.com/realm/SwiftLint) | 350,008 | 5/5/3/2/1 | 70 | Hold | Check one rule on large projects. Output formatters do not implement lint rules. [Lead](https://github.com/sharat/swizzy-rs) |
| 6 | [xcresultparser](https://github.com/a7ex/xcresultparser) | 127,764 | 4/4/3/3/2 | 67 | Compare | Compare nested JUnit cases against xcresult-json. Check for an Apple toolchain dependency. [Lead](https://github.com/a7ex/xcresultparser/issues/77) |
| 7 | [swiftformat](https://github.com/nicklockwood/SwiftFormat) | 92,948 | 3/5/3/3/1 | 64 | Hold | Require identical behavior on real Swift code. A syntax change can alter semantics. [Lead](https://github.com/nicklockwood/SwiftFormat/issues/3049) |
| 8 | [kustomize](https://github.com/kubernetes-sigs/kustomize) | 167,926 | 4/4/2/3/2 | 62 | Compare | Compare overlay builds with kustomizer. Transformer semantics dominate implementation effort. [Lead](https://github.com/andyyu2004/kustomizer) |
| 9 | [xctesthtmlreport](https://github.com/XCTestHTMLReport/XCTestHTMLReport) | 104,285 | 3/4/3/3/2 | 62 | Compare | A repeated failing test is a useful fixture. Reuse the xcresultparser experiment. [Lead](https://github.com/XCTestHTMLReport/XCTestHTMLReport/issues/592) |
| 10 | [docker-compose](https://docs.docker.com/compose/) | 364,543 | 5/5/2/1/1 | 61 | Hold | Test configuration normalization only. Full service orchestration is too broad. [Lead](https://crates.io/crates/docker_compose) |
| 11 | [git-lfs](https://git-lfs.com/) | 262,923 | 5/4/2/2/1 | 61 | Compare | Inspect the existing Rust client before any protocol work. [Lead](https://crates.io/crates/git-lfs) |
| 12 | [gomplate](https://gomplate.ca/) | 53,080 | 2/3/4/3/3 | 60 | Hold | Compare a local YAML datasource and nested Go templates. No demonstrated performance problem yet. [Lead](https://github.com/hairyhenderson/gomplate) |
| 13 | [watchman](https://meta.github.io/watchman/) | 229,657 | 4/4/2/2/2 | 58 | Compare | Compare a persistent subscription with watchexec on large source trees. [Lead](https://github.com/watchexec/watchexec) |
| 14 | [lcov](https://github.com/linux-test-project/lcov) | 167,082 | 4/3/2/3/2 | 58 | Hold | Differential HTML reports remain unmeasured. No new benchmark queued. [Lead](https://github.com/mozilla/grcov) |
| 15 | [gettext](https://www.gnu.org/software/gettext/) | 91,415 | 3/3/3/3/2 | 58 | Hold | Test one msgfmt validation mode. Bindings alone give no evidence of compatibility. [Lead](https://www.gnu.org/software/gettext/) |
| 16 | [sourcekitten](https://github.com/jpsim/SourceKitten) | 79,671 | 3/3/4/2/1 | 57 | Hold | Measure source metadata export first. A native tool may still depend on the Swift toolchain. [Lead](https://github.com/jpsim/SourceKitten) |
| 17 | [helmfile](https://github.com/helmfile/helmfile) | 41,991 | 2/4/3/3/2 | 57 | Hold | Limit evaluation to offline rendering. Helm and Go templates make full compatibility costly. [Lead](https://docs.rs/helm-rs/) |
| 18 | [gradle](https://www.gradle.org/) | 205,095 | 4/5/2/1/1 | 56 | Hold | Compare build startup with a warm daemon. JVM plugins constrain replacement. [Lead](https://github.com/gradle/gradle) |
| 19 | [cocoapods](https://cocoapods.org/) | 348,102 | 5/3/2/1/1 | 53 | Hold | Isolate dependency graph rendering from the Ruby resolver. [Lead](https://github.com/Binlogo/pod-tree) |
| 20 | [shfmt](https://github.com/mvdan/sh) | 96,861 | 3/4/2/2/2 | 53 | Compare | Check shell round trips against existing wrappers and the upstream printer. [Lead](https://github.com/mvdan/sh/issues/1508) |
| 21 | [ansible-lint](https://docs.ansible.com/projects/lint/) | 45,235 | 2/4/2/3/2 | 52 | Upstream | Measure directory expansion separately. Fixing a quadratic traversal may suffice. [Lead](https://github.com/ansible/ansible-lint/issues/5312) |
| 22 | [clang-format](https://clang.llvm.org/docs/ClangFormat.html) | 78,161 | 3/5/2/1/1 | 51 | Hold | Measure batching existing binaries before replacing a language frontend. [Lead](https://github.com/lmapii/run-clang-format) |
| 23 | [terraform-docs](https://terraform-docs.io/) | 72,595 | 3/3/2/2/3 | 51 | Compare | Test README insertion against tfdoc. A plugin may suffice. [Lead](https://github.com/dtennander/tfdoc) |
| 24 | [meson](https://mesonbuild.com/) | 62,712 | 3/4/2/2/1 | 51 | Hold | Measure incremental configure time before considering interpreter work. [Lead](https://mesonbuild.com/) |
| 25 | [moreutils](https://joeyh.name/code/moreutils/) | 34,678 | 2/3/2/3/3 | 50 | Compare | Check individual utilities before treating the suite as a single gap. [Lead](https://crates.io/crates/rusty-sponge) |
| 26 | [podman-compose](https://github.com/containers/podman-compose) | 38,605 | 2/4/2/2/2 | 48 | Compare | Compare offline compose conversion with Podlet before touching runtime features. [Lead](https://github.com/containers/podlet) |
| 27 | [libtool](https://www.gnu.org/software/libtool/) | 110,645 | 3/3/2/2/1 | 47 | Compare | Check whether libtool-rs covers a single link operation. Platform edge cases matter. [Lead](https://github.com/kanru/libtool-rs) |
| 28 | [xmlstarlet](https://xmlstarlet.github.io/) | 52,966 | 2/3/2/2/3 | 46 | Compare | Check namespace-aware edits against oxml before adding a CLI. [Lead](https://crates.io/crates/oxml-cli) |
| 29 | [swift-format](https://github.com/swiftlang/swift-format) | 24,295 | 1/4/3/2/1 | 46 | Hold | The official Swift syntax dependency raises the compatibility cost. [Lead](https://github.com/swiftlang/swift-format) |
| 30 | [openapi-generator](https://openapi-generator.tech/) | 23,353 | 1/3/2/3/2 | 43 | Compare | Compare a single generated Rust client with Progenitor. [Lead](https://github.com/oxidecomputer/progenitor) |
