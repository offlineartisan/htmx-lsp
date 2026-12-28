# Flow Ledger: `ThePrimeagen/htmx-lsp`

## Project Rules (`rattlecage-pr` §1)

1. **Effective license & `rattle-opt` visibility:**
   - Repo root `LICENSE`: MIT License (`Copyright (c) 2023 ThePrimeagen`). `Cargo.toml`: `license = "MIT"`.
   - Touched files (`lsp/src/text_store.rs`, `lsp/src/tree_sitter.rs`, `lsp/src/tree_sitter_querier.rs`, `lsp/src/handle.rs`): no per-file license headers; governed by repo-root MIT license.
   - `rattle-opt` branch is permissive (MIT) and may be published on `offlineartisan/htmx-lsp`.
2. **AI policy (quoted):**
   - None stated in `README.md`, `.github/`, or any `CONTRIBUTING` file (`CONTRIBUTING.md` is absent).
3. **Issue or go-ahead required first?**
   - No. `README.md` says: `"If you want to fill in documentation or help with autocompletes please open an issue/pr!"`
4. **Base branch and PR template:**
   - Base branch: `master` (`a05bf01d33710f1e86e3e4165badda9826a7a9bb`).
   - PR template: none present in `.github/`.
5. **Required tests / checks / changelog / hardware:**
   - CI (`.github/workflows/ci.yml`):
     - `cargo clippy -- -Dclippy::all -D warnings`
     - `cargo fmt --check`
     - `cargo test --workspace`
   - No changelog file or special hardware requirements.
6. **Open and recently merged PRs touching the same files:**
   - Open `#71` (`fix(lsp): handle shutdown gracefully`): touches `lsp/src/lib.rs` only — no overlap.
   - Open `#68` (`feat: switch to gen-lsp-types`): replaces `lsp_types` with `gen_lsp_types` across `Cargo.toml`, `Cargo.lock`, `util/Cargo.toml`, `lsp/src/lib.rs`, `lsp/src/handle.rs`, `lsp/src/text_store.rs`. Independent of our perf work; we keep `lsp_types` untouched.
   - Open `#49` (`Extension completions`): touches `lsp/src/htmx/mod.rs`, `lsp/src/lib.rs`, `lsp/src/text_store.rs`, `lsp/src/tree_sitter.rs`, plus docs. Independent topic; we do not touch extension completions or `htmx/`.
   - Closed `#43` (`Tree-sitter Performance`): closed unmerged.
   - Recently merged `#56` (`a05bf01`), `#62` (`cd53ae7`), `#60` (`4145e1c`), `#57` (`3283fac`): already in `upstream/master`.

## Proof Verification (`rattle-opt`)

- Pinned proof commit URL (verified HTTP 200 logged out):
  `https://github.com/offlineartisan/htmx-lsp/blob/40f3e4d73d1cd5becb778d84c9f31c0af231bd02/rattle_opt/opt/src/lib.rt`
- Machine: `AMD Ryzen 9 7900X3D 12-Core Processor` (`x86_64`, Linux `7.3.6-11-omarchy`).
- Command: `rattle_opt/scripts/check.sh`
  - Axioms: `0`, unproved targets: `0`.
  - Theorem tests: `//base:htmx_base_test` PASS, `//opt:htmx_opt_test` PASS.
  - C ABI bridge (`libhtmx_rattle.so`): `ud2=0` for `htmx_rattle_compute_edit_span_opt`, `htmx_rattle_word_bounds_base`, `htmx_rattle_word_bounds_opt`.
  - Python ctypes FFI parity (`py_harness/test_rattle_ffi.py`): `edit_span=2010`, `word_bounds=2007`, `0` mismatches.
- Duplicate scan: `python3 /home/offlineartisan/rattle/docs/dsp/tools/dup_scan.py --min 2 --extra .` — `0` duplicates.
- Planted-bug checks (`bazel build //opt:htmx_opt`):
  - Bug 1 (edit-span overlap `old_end > 0 && new_end > 0`): CAUGHT RED (`compute_edit_span_opt-loop-old_end-preserved`, `loop-old_end-smaller`).
  - Bug 2 (word-bounds off-by-one `start -= 1` before `break`): CAUGHT RED (`word_bounds_opt-loop-j-init`).

## Native Rust Patch & Verification

- Topic branch: `perf/incremental-parse-and-query-cache` (`bb65a2ef24d8846a299606f93c9e770ae3e63e74`)
- Fork draft PR: `https://github.com/offlineartisan/htmx-lsp/pull/1` (closed after byte-for-byte diff match)
- Upstream PR: `https://github.com/ThePrimeagen/htmx-lsp/pull/72`
- CI checks on `bb65a2e`:
  - `cargo fmt --check`: PASS
  - `cargo clippy -- -Dclippy::all -D warnings`: PASS
  - `cargo clippy --workspace -- -Dclippy::all -D warnings`: PASS
  - `cargo test --workspace`: PASS (`21 passed; 0 failed`)
- Native planted-bug checks (`cargo test --workspace`):
  - Bug 1 (edit-span overlap `old_end > 0 && new_end > 0` in `lsp/src/text_store.rs`): CAUGHT RED (`test_compute_edit_span_invariants_and_edges`, `test_incremental_parse_matches_fresh_parse`).
  - Bug 2 (first-capture-wins in `lsp/src/tree_sitter_querier.rs`): CAUGHT RED (5 tests failed).
  - Bug 3 (`find_word_at_pos` end fallback `bytes.len()` instead of `col` in `lsp/src/text_store.rs`): CAUGHT RED (`test_find_word_at_pos_matches_reference`).
- Untificate prose score on PR body: `0.66` violations/100w (0 semicolons, 0 contractions, 0 passive voice, 0 banned/marketing words).

## Benchmarks (Pinned CPU 0, `--release --locked`, `--level OFF`, 5 interleaved A/B rounds)

- CPU: `AMD Ryzen 9 7900X3D 12-Core Processor` (`x86_64`, Linux `7.3.6-11-omarchy`, `taskset -c 0`)
- Toolchain: `rustc 1.101.0 (4fe83d837 2026-12-22)`, `cargo 1.101.0`
- Release binary size: `5,641,064` bytes (`a05bf01`) -> `5,646,864` bytes (`bb65a2e`, `+5,800` B / `+0.10%`)
- End-to-end JSON-RPC response parity across all 15 `(rows, scenario)` cases: **EXACT (0 mismatches)**

| Rows | Size | Scenario | Base med (us) | Opt med (us) | Speedup | Parity |
|---:|---:|---|---:|---:|---:|---|
| 10 | 1.7 KB | `comp_val` | 336.9 | 54.5 | 6.18x | EXACT |
| 10 | 1.7 KB | `comp_key` | 448.9 | 227.9 | 1.97x | EXACT |
| 10 | 1.7 KB | `edit+comp` | 366.3 | 82.6 | 4.43x | EXACT |
| 10 | 1.7 KB | `noop_edit+comp` | 364.6 | 72.3 | 5.04x | EXACT |
| 10 | 1.7 KB | `hover` | 32.2 | 31.9 | 1.01x | EXACT |
| 100 | 16.5 KB | `comp_val` | 1,082.0 | 54.5 | 19.85x | EXACT |
| 100 | 16.5 KB | `comp_key` | 1,186.5 | 238.0 | 4.99x | EXACT |
| 100 | 16.5 KB | `edit+comp` | 1,149.7 | 153.3 | 7.50x | EXACT |
| 100 | 16.5 KB | `noop_edit+comp` | 1,156.0 | 110.2 | 10.49x | EXACT |
| 100 | 16.5 KB | `hover` | 33.9 | 33.6 | 1.01x | EXACT |
| 400 | 66.0 KB | `comp_val` | 3,508.9 | 56.8 | 61.79x | EXACT |
| 400 | 66.0 KB | `comp_key` | 3,604.6 | 242.6 | 14.86x | EXACT |
| 400 | 66.0 KB | `edit+comp` | 3,713.2 | 424.4 | 8.75x | EXACT |
| 400 | 66.0 KB | `noop_edit+comp` | 3,696.4 | 272.7 | 13.55x | EXACT |
| 400 | 66.0 KB | `hover` | 38.6 | 37.4 | 1.03x | EXACT |
