# Target Sheet: `ThePrimeagen/htmx-lsp`

- **Repository:** `https://github.com/ThePrimeagen/htmx-lsp`
- **License:** MIT (`LICENSE`, `Cargo.toml`)
- **Base commit:** `a05bf01` (`master`: `Implemented quote completions for attribute names (#56)`)
- **Language / Toolchain:** Rust (`rustc 1.101.0`, `cargo 1.101.0`, `tree-sitter 0.20.10`, `tree-sitter-html 0.19.0`)
- **Hotspot (`lsp/src/tree_sitter.rs:113`):** `// TODO: Gallons of perf work can be done starting here`
  1. Every `textDocument/completion` clones the entire document `String` out of `TEXT_STORE`, allocates a new `tree_sitter::Parser`, loads the HTML grammar, parses the entire document from scratch, and compiles one or two Tree-sitter `Query` objects from scratch while allocating a `HashMap<String, CaptureDetails>` and cloning every capture string.
  2. Every `textDocument/hover` clones the entire document `String` out of `TEXT_STORE`, clones the line `String` inside `find_word_at_pos`, and scans the entire prefix `0..col` forward.

## Verified Rattle Kernels (`rattle_opt/`)

| Kernel | Crate | Property Proved | Axioms | `ud2` traps |
|---|---|---|---|---|
| `is_ident_byte` | `//base:htmx_base` | Exact equivalence to `specs.is_ident` | 0 | N/A (inlined) |
| `word_bounds_base` | `//base:htmx_base` | Forward two-pass scan computes `(word_start, word_end)` with `0 <= start <= col <= end <= len` | 0 | 0 (`htmx_rattle_word_bounds_base`) |
| `compute_edit_span_opt` | `//opt:htmx_opt` | Minimal non-overlapping single-diff `(start, old_end, new_end)` satisfies `start <= old_end <= old.len`, `start <= new_end <= new.len`, equal suffix lengths, `prefix_eq` and `suffix_eq` | 0 | 0 (`htmx_rattle_compute_edit_span_opt`) |
| `word_bounds_opt` | `//opt:htmx_opt` | Backward-from-cursor word-start scan equals `word_bounds_base` (`word_start` and `word_end`) on every valid `(line, col)` | 0 | 0 (`htmx_rattle_word_bounds_opt`) |

## Verification Summary

- **Proof & FFI script:** `rattle_opt/scripts/check.sh` — **PASS** (`0` axioms, `0` unproved targets, `//base:htmx_base_test` & `//opt:htmx_opt_test` PASS, `0` `ud2` traps across all 3 C-ABI exports, Python ctypes FFI parity: `edit_span=2010`, `word_bounds=2007`, `0` mismatches).
- **Duplicate scan:** `python3 /home/offlineartisan/rattle/docs/dsp/tools/dup_scan.py --min 2 --extra .` — **0 duplicates**.
- **Planted-bug checks (`bazel build //opt:htmx_opt`):**
  1. Edit-span overlap bug (`while old_end > 0 && new_end > 0` instead of `> start`): **CAUGHT RED** (`compute_edit_span_opt-loop-old_end-preserved` & `loop-old_end-smaller` rejected).
  2. Word-bounds off-by-one bug (`start -= 1` before `break` on non-ident byte): **CAUGHT RED** (`word_bounds_opt-loop-j-init` rejected).
