#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

DISK_CACHE="${RATTLE_BAZEL_DISK_CACHE:-$HOME/.cache/rattle-bazel-disk-cache}"
BAZEL_FLAGS=()
if [[ -n "$DISK_CACHE" ]]; then
  BAZEL_FLAGS+=("--disk_cache=$DISK_CACHE")
fi

echo "==> 1. Checking for axioms / unproved targets"
if grep -rnE '\baxiom\b|proved *= *False|unproved' base opt src BUILD.bazel; then
  echo "ERROR: found axiom or unproved target" >&2
  exit 1
fi
echo "OK: 0 axioms, 0 unproved targets"

echo "==> 2. Running Rattle theorem tests"
bazel test "${BAZEL_FLAGS[@]}" --nocache_test_results //base:htmx_base_test //opt:htmx_opt_test

echo "==> 3. Building C ABI bridge and libhtmx_rattle.so"
bazel build "${BAZEL_FLAGS[@]}" //:htmx_bridge //:libhtmx_rattle.so

mkdir -p build
cp -f bazel-bin/libhtmx_rattle.so build/libhtmx_rattle.so
chmod 0755 build/libhtmx_rattle.so

echo "==> 4. Auditing exported symbols for unexpected ud2 traps"
for sym in htmx_rattle_compute_edit_span_opt htmx_rattle_word_bounds_base htmx_rattle_word_bounds_opt; do
  ud2_cnt=$(objdump -d --disassemble="$sym" build/libhtmx_rattle.so | grep -c '\bud2\b' || true)
  echo "  $sym: ud2=$ud2_cnt"
  if [[ "$ud2_cnt" != "0" ]]; then
    echo "ERROR: unexpected ud2 trap in $sym" >&2
    exit 1
  fi
done

echo "==> 5. Running Python ctypes FFI parity harness"
python3 py_harness/test_rattle_ffi.py build/libhtmx_rattle.so

echo "ALL RATTLE CHECKS PASSED"
