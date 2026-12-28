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
   - Base branch: `master` (`a05bf01`).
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

## Native Rust Patch & Benchmarks

- Topic branch: `perf/incremental-parse-and-query-cache` (pending implementation & measurement).
- Upstream PR: pending.
