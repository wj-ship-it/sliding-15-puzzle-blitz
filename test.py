import glob
import os
import resource
import subprocess
import sys
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MAIN_PY = os.path.join(BASE_DIR, "main.py")
KIT_EXAMPLES = os.path.join(
    BASE_DIR,
    "u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012-kit",
    "examples",
)


def run_main(stdin_text):
    r0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    t0 = time.perf_counter()
    proc = subprocess.run(
        [sys.executable, MAIN_PY],
        input=stdin_text,
        text=True,
        capture_output=True,
        check=True,
    )
    t1 = time.perf_counter()
    r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    wall_ms = (t1 - t0) * 1000.0
    cpu_ms = ((r1.ru_utime - r0.ru_utime) + (r1.ru_stime - r0.ru_stime)) * 1000.0
    return proc.stdout.strip().splitlines(), wall_ms, cpu_ms


def test_unit_cases():
    solved = (
        "1 2 3 4\n"
        "5 6 7 8\n"
        "9 10 11 12\n"
        "13 14 15 0\n"
    )
    out, wall, cpu = run_main(solved)
    assert out == ["0"], f"solved expected ['0'], got {out}"
    print(f"[PASS] solved=0 (wall={wall:.1f}ms, cpu={cpu:.1f}ms)")

    one_move_h = (
        "1 2 3 4\n"
        "5 6 7 8\n"
        "9 10 11 12\n"
        "13 14 0 15\n"
    )
    out, wall, cpu = run_main(one_move_h)
    assert out == ["1"], f"one-move (horizontal) expected ['1'], got {out}"
    print(f"[PASS] one-move(h)=1 (wall={wall:.1f}ms, cpu={cpu:.1f}ms)")

    one_move_v = (
        "1 2 3 4\n"
        "5 6 7 8\n"
        "9 10 11 0\n"
        "13 14 15 12\n"
    )
    out, wall, cpu = run_main(one_move_v)
    assert out == ["1"], f"one-move (vertical) expected ['1'], got {out}"
    print(f"[PASS] one-move(v)=1 (wall={wall:.1f}ms, cpu={cpu:.1f}ms)")

    sample = (
        "2 3 7 4\n"
        "1 5 0 8\n"
        "9 6 10 12\n"
        "13 14 11 15\n"
    )
    out, wall, cpu = run_main(sample)
    assert out == ["9"], f"sample expected ['9'], got {out}"
    print(f"[PASS] sample=9 (wall={wall:.1f}ms, cpu={cpu:.1f}ms)")


def test_seven_cases():
    in_files = sorted(glob.glob(os.path.join(KIT_EXAMPLES, "input", "*.in")))
    assert len(in_files) == 7, f"Expected 7 cases, found {len(in_files)}"

    total_wall = 0.0
    total_cpu = 0.0
    total_boards = 0

    print("\n--- 7 Benchmark Cases ---")
    for ipath in in_files:
        case_id = os.path.basename(ipath)[:-3]
        ref_path = os.path.join(KIT_EXAMPLES, "reference", f"{case_id}.out")
        expected = open(ref_path).read().strip().splitlines()
        inp = open(ipath).read()

        actual, wall_ms, cpu_ms = run_main(inp)
        assert actual == expected, (
            f"Case {case_id} mismatch:\n"
            f"  expected: {expected}\n"
            f"  actual:   {actual}"
        )
        total_wall += wall_ms
        total_cpu += cpu_ms
        total_boards += len(expected)
        print(
            f"[PASS] {case_id:12s} ({len(expected):2d} boards): "
            f"wall={wall_ms:6.1f}ms  cpu={cpu_ms:6.1f}ms"
        )

    print(
        f"\nTOTAL (7 cases, {total_boards} boards): "
        f"wall={total_wall:.1f}ms  cpu={total_cpu:.1f}ms"
    )
    assert total_cpu < 400.0, f"Total CPU {total_cpu:.1f}ms exceeded 400ms goal"
    print("Goal check: 7 cases total CPU < 400ms PASSED.")


if __name__ == "__main__":
    test_unit_cases()
    test_seven_cases()
