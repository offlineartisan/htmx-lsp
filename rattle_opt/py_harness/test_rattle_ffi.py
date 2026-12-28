#!/usr/bin/env python3
"""Direct ctypes FFI parity harness for libhtmx_rattle.so."""

import ctypes
import random
import sys


def load_lib(path: str):
    lib = ctypes.CDLL(path)
    lib.htmx_rattle_compute_edit_span_opt.argtypes = [
        ctypes.c_char_p, ctypes.c_size_t,
        ctypes.c_char_p, ctypes.c_size_t,
        ctypes.POINTER(ctypes.c_uint64), ctypes.c_size_t,
    ]
    lib.htmx_rattle_compute_edit_span_opt.restype = None

    for name in ("htmx_rattle_word_bounds_base", "htmx_rattle_word_bounds_opt"):
        fn = getattr(lib, name)
        fn.argtypes = [
            ctypes.c_char_p, ctypes.c_size_t,
            ctypes.c_size_t,
            ctypes.POINTER(ctypes.c_uint64), ctypes.c_size_t,
        ]
        fn.restype = None
    return lib


def is_ident(b: int) -> bool:
    return (48 <= b <= 57) or (65 <= b <= 90) or (97 <= b <= 122) or b in (95, 45)


def py_word_bounds(buf: bytes, col: int):
    start = 0
    for i in range(col):
        if not is_ident(buf[i]):
            start = i + 1
    end = col
    for j in range(col, len(buf)):
        if not is_ident(buf[j]):
            end = j
            break
    return start, end


def main():
    lib = load_lib(sys.argv[1])
    rng = random.Random(20261228)

    # 1. Edit span parity & invariant check
    edge_pairs = [
        (b"", b""),
        (b"", b"abc"),
        (b"abc", b""),
        (b"abc", b"abc"),
        (b"aaa", b"aa"),
        (b"aa", b"aaa"),
        (b"aaaa", b"aa"),
        (b"<div hx-swap=\"\"></div>", b"<div hx-swap=\"innerHTML\"></div>"),
        (b"<div hx-t ></div>", b"<div hx-target=\"\" ></div>"),
        (b"ab", b"ba"),
    ]
    for _ in range(2000):
        n = rng.randint(0, 120)
        old = bytes(rng.choice(b"abc<>=-\" \n") for _ in range(n))
        pos = rng.randint(0, n)
        del_len = rng.randint(0, n - pos)
        ins = bytes(rng.choice(b"abc<>=-\" \n") for _ in range(rng.randint(0, 20)))
        new = old[:pos] + ins + old[pos + del_len:]
        edge_pairs.append((old, new))

    out3 = (ctypes.c_uint64 * 3)()
    for old, new in edge_pairs:
        lib.htmx_rattle_compute_edit_span_opt(old, len(old), new, len(new), out3, 3)
        s, oe, ne = int(out3[0]), int(out3[1]), int(out3[2])
        assert 0 <= s <= oe <= len(old)
        assert 0 <= s <= ne <= len(new)
        assert len(old) - oe == len(new) - ne
        assert old[:s] == new[:s]
        assert old[oe:] == new[ne:]
        if old == new:
            assert s == oe == ne == len(old)

    # 2. Word bounds parity
    word_cases = [
        (b"", 0),
        (b"hx-target", 0),
        (b"hx-target", 4),
        (b"hx-target", 9),
        (b"<div hx-target=\"next\"></div>", 13),
        (b"<div hx-target=\"next\"></div>", 14),
        (b"   ", 2),
    ]
    for _ in range(2000):
        n = rng.randint(0, 150)
        buf = bytes(rng.choice(b"hx-target_09AZ <>=/\"\n") for _ in range(n))
        col = rng.randint(0, n)
        word_cases.append((buf, col))

    out_b = (ctypes.c_uint64 * 2)()
    out_o = (ctypes.c_uint64 * 2)()
    for buf, col in word_cases:
        lib.htmx_rattle_word_bounds_base(buf, len(buf), col, out_b, 2)
        lib.htmx_rattle_word_bounds_opt(buf, len(buf), col, out_o, 2)
        py_res = py_word_bounds(buf, col)
        b_res = (int(out_b[0]), int(out_b[1]))
        o_res = (int(out_o[0]), int(out_o[1]))
        assert b_res == o_res == py_res, f"mismatch on {buf!r} col={col}: {b_res} vs {o_res} vs {py_res}"

    print(f"FFI PARITY OK: edit_span={len(edge_pairs)}, word_bounds={len(word_cases)}, 0 mismatches")


if __name__ == "__main__":
    main()
