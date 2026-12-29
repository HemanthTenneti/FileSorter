"""Check and time the Blood port against ../../fileSort.py.

    python compare.py check FILESORTER_EXE [--cases N]
    python compare.py bench FILESORTER_EXE [--sizes 0 100 1000] [--runs 10] [--shipped-runs 5]

Everything happens in a temporary folder. `shipped` is fileSort.py run as is, so it needs
customtkinter and a display. `headless` runs the same three functions without the window or the
half-second sleep.
"""
import argparse, ast, json, os, random, shutil, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
sys.dont_write_bytecode = True
from fileExtensions import commonFileTypes  # noqa: E402

# A virtual environment's python.exe on Windows only starts the real one, which would add a process
# start to every Python time. Run the real one, and let it import what this one can.
PYTHON = getattr(sys, "_base_executable", None) or sys.executable
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
os.environ["PYTHONPATH"] = os.pathsep.join(p for p in sys.path if p.endswith("site-packages"))
STEPS = ("createFolder", "sortFiles", "deleteEmptyFolders")


def headless_script(tmp):
    """Write a script holding only the sorting functions, copied from fileSort.py."""
    source = (REPO / "fileSort.py").read_text(encoding="utf-8")
    funcs = [ast.get_source_segment(source, n) for n in ast.parse(source).body
             if isinstance(n, ast.FunctionDef) and n.name in STEPS]
    assert len(funcs) == len(STEPS)
    shutil.copy(REPO / "fileExtensions.py", tmp)
    path = Path(tmp) / "headless.py"
    path.write_text("import os, shutil, sys\nfrom fileExtensions import commonFileTypes\n"
                    + "\n\n".join(funcs) + "\n"
                    + "".join(f"{s}(sys.argv[1])\n" for s in STEPS), encoding="utf-8")
    return [PYTHON, str(path)]


def tree(root):
    """Every path under root with its contents. Names are compared as the system compares them:
    when `A.TXT` replaces `a.txt` on Windows, Python keeps the old spelling and Blood the new."""
    out = {}
    for d, dirs, files in os.walk(root):
        for n in dirs:
            out[os.path.normcase(os.path.relpath(os.path.join(d, n), root))] = None
        for n in files:
            p = os.path.join(d, n)
            out[os.path.normcase(os.path.relpath(p, root))] = Path(p).read_bytes()
    return out


def random_folder(root, rng):
    os.makedirs(root)
    exts = list(commonFileTypes)
    folders = sorted(set(commonFileTypes.values())) + ["Others"]
    stems = ["a", "b c", "日本", "é", "x.y", ".dot", "UPPER", "-n", "100%"]

    def name():
        ext = rng.choice(exts + ["weird", "ÄB", ""])
        if rng.random() < 0.3:
            ext = ext.upper()
        return rng.choice([f"{rng.choice(stems)}{rng.randrange(6)}.{ext}", ext or "none"])

    def put(path):
        if not os.path.exists(path):
            Path(path).write_bytes(rng.randbytes(8))

    for f in rng.sample(folders, 5):
        os.makedirs(os.path.join(root, f), exist_ok=True)
        for _ in range(rng.randrange(4)):
            put(os.path.join(root, f, name().rstrip(". ")))
    for i in range(3):
        os.makedirs(os.path.join(root, f"mine{i}"), exist_ok=True)
    put(os.path.join(root, "mine0", "keep.txt"))
    for _ in range(rng.randrange(40)):
        n = name().rstrip(". ")
        put(os.path.join(root, n))
        if rng.random() < 0.15:  # the same name already sorted: must be replaced
            f = os.path.join(root, commonFileTypes.get(n.split(".")[-1].lower(), "Others"))
            os.makedirs(f, exist_ok=True)
            put(os.path.join(f, n))


def check_one(exe, head, tmp, seed):
    """Sort one random folder with both tools. Returns (files sorted, what differed or None)."""
    a, b = os.path.join(tmp, f"py{seed}"), os.path.join(tmp, f"bl{seed}")
    random_folder(a, random.Random(seed))
    shutil.copytree(a, b)
    files = sum(os.path.isfile(os.path.join(a, n)) for n in os.listdir(a))
    r = [subprocess.run([*c, d], capture_output=True) for c, d in ((head, a), ([exe], b))]
    ta, tb = tree(a), tree(b)
    if ta == tb and [x.returncode for x in r] == [0, 0]:
        return files, None
    paths = [k for k in {*ta, *tb} if ta.get(k, 0) != tb.get(k, 0)]
    return files, (seed, [x.returncode for x in r], r[0].stderr[-300:], r[1].stderr, paths[:10])


def check(exe, cases):
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(4) as pool:
        head = headless_script(tmp)
        done = list(pool.map(lambda seed: check_one(exe, head, tmp, seed), range(cases)))
    bad = [d for _, d in done if d]
    for d in bad:
        print("DIFFERENT", *d)
    print(f"{cases} random folders, {sum(n for n, _ in done)} files, {len(bad)} different")
    return 1 if bad else 0


def bench(exe, sizes, runs, shipped_runs):
    exts = list(commonFileTypes) + ["weird"]
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        tools = {"blood": ([exe], runs), "headless": (headless_script(tmp), runs),
                 "shipped": ([PYTHON, str(REPO / "fileSort.py")], shipped_runs)}
        for size in sizes:
            root = os.path.join(tmp, f"n{size}")
            os.makedirs(root)
            names = [f"file{i:06}.{exts[i % len(exts)]}" for i in range(size)]
            for n in names:
                Path(root, n).write_bytes(b"x" * 1024)
            times = {t: [] for t in tools}
            for i in range(-1, runs):  # run -1 warms the caches and is not counted
                order = [t for t in tools if i < tools[t][1]]
                random.Random(i).shuffle(order)
                for t in order:
                    t0 = time.perf_counter()
                    subprocess.run([*tools[t][0], root], check=True, stdout=subprocess.DEVNULL)
                    dt = time.perf_counter() - t0
                    left = [e for e in os.scandir(root) if e.is_file()]
                    back = [(e.path, f) for e in os.scandir(root) if e.is_dir() for f in os.listdir(e.path)]
                    assert not left and len(back) == size, (t, len(left), len(back))
                    for d, f in back:
                        os.rename(os.path.join(d, f), os.path.join(root, f))
                    for d in {d for d, _ in back}:
                        os.rmdir(d)
                    if i >= 0:
                        times[t].append(dt * 1000)
            results[size] = times
            for t, xs in times.items():
                if xs:
                    print(f"{size:>6} files  {t:<9} median {statistics.median(xs):8.1f} ms   "
                          f"min {min(xs):8.1f}   max {max(xs):8.1f}   n={len(xs)}", flush=True)
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["check", "bench"])
    ap.add_argument("exe", type=lambda p: str(Path(p).resolve()))
    ap.add_argument("--cases", type=int, default=60)
    ap.add_argument("--sizes", type=int, nargs="+", default=[0, 100, 1000])
    ap.add_argument("--runs", type=int, default=10)
    ap.add_argument("--shipped-runs", type=int, default=5)
    ap.add_argument("--json")
    a = ap.parse_args()
    if a.mode == "check":
        sys.exit(check(a.exe, a.cases))
    r = bench(a.exe, a.sizes, a.runs, a.shipped_runs)
    if a.json:
        Path(a.json).write_text(json.dumps(r))
