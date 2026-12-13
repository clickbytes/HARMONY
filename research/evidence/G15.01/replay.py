"""Cross-check main CLI output, the dedicated binary and two independent references."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tests/network"))
from audit import MODELS, STEPS, check_run, digest, reference


def invoke(args, directory):
    result = subprocess.run(args, cwd=directory, capture_output=True, check=True, timeout=15)
    assert not result.stderr, result.stderr
    return result.stdout


def replay(cli, solver, case, directory):
    path = MODELS / (case + ".json")
    source = path.read_bytes()
    ref, exact, scipy = reference(case)
    runs = []
    previous = None
    for steps in STEPS:
        args = [cli, "run", path, "--steps-per-second", str(steps), "--json"]
        output = invoke(args, directory)
        assert output == invoke([solver, path, str(steps)], directory), (case, steps)
        assert output == invoke(args, directory), (case, steps, "repeat")
        run = check_run(json.loads(output), case, steps, exact, scipy, source)
        errors = run["max_error_mol"]
        error = errors["matrix_stock"]
        if previous is not None and previous > 1e-12:
            assert error <= previous / 8, (case, steps, previous, error)
        previous = error
        runs.append(dict(steps_per_s=steps, evaluations=run["evaluations"],
                         stdout_sha256=digest(output), max_error_mol=errors))
    assert not list(Path(directory).iterdir()), "unexpected output files"
    assert source == path.read_bytes(), "input changed"
    return dict(input_sha256=digest(source), input_sha256_lf=ref["input_sha256_lf"],
                reference_difference_mol=max(ref["max_difference_mol"].values()), runs=runs)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit("Use unoptimized Python with the harmony and harmony-network executables")
    cli, solver = (Path(arg).resolve(strict=True) for arg in sys.argv[1:])
    with tempfile.TemporaryDirectory() as work:
        cases = {case: replay(cli, solver, case, work) for case in ("pair", "ramp")}
    print(json.dumps(dict(cli_sha256=digest(cli.read_bytes()), solver_sha256=digest(solver.read_bytes()),
                          cases=cases), indent=2, allow_nan=False))
