"""Reconstruct the reviewed consumer table from the original three studies."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
BASE = "f6ea2602056951745b76439dcdac609ad0280b93"
PROTOCOL = "tests/invalidation/protocol.md"
MODEL = "registry/models.lock.json"
REPLAY = "research/replay-index.json"
PACKAGE = "knowledge/packages/transport/package.json"
INDEX = "registry/consumers.json"


def digest(data):
    return sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def read(path):
    return json.loads((ROOT/path).read_bytes())


def require(condition, label):
    if not condition:
        raise ValueError(label)


def role(path):
    if path in ("knowledge/constants/codata.json", "research/evidence/G02.04/central-values.json"):
        return "calibration"
    if path.endswith("/context.json") or path in {
        "docs/spec/feedback/gap-0001.json", "knowledge/packages/transport/compartment.json",
        "knowledge/packages/transport/slab.json",
    }:
        return "context"
    return "artifact"


def derive(resolver):
    protocol = (ROOT/PROTOCOL).read_text(encoding="utf-8")
    rows = protocol.split("```text\n")[1].split("```")[0].splitlines()
    require(len(rows) == 92, "protocol length")
    sources = {}
    for line in rows[10:]:
        pin, path = line.split("  ")
        local = ROOT/path
        require(local.resolve() == local and local.is_file(), path)
        require(digest(local.read_bytes()) == pin, path)
        sources[path] = {"role": role(path), "sha256_lf": pin}
    require(len(sources) == 82, "pin count")
    records = []

    def node(identity, kind, *groups):
        records.append(dict(id=identity, kind=kind, alternatives=[sorted(g) for g in groups]))
        return identity

    def check(pins):
        for path, pin in pins.items():
            require(sources[path]["sha256_lf"] == pin, path)
        return list(pins)

    check({s["path"]: s["sha256_lf"] for s in read(MODEL)["sources"]})
    common = node("resolver@0.1.0", "binding",
                  [MODEL, "research/reviews/G02.05.md", "research/evidence/G02.05/audit.json",
                   *(s for s in sources if s.startswith("crates/harmony-registry/"))])
    for case in ("exchange", "thermal", "hydrogen"):
        raw = subprocess.run([resolver, case], cwd=ROOT, timeout=10,
                             capture_output=True, check=True).stdout
        expected = read("research/evidence/G02.05/audit.json")["cases"][case]
        require(sha256(raw).hexdigest() == expected["stdout_sha256"], case)
        plan = json.loads(raw)["plan"]
        for step in plan["steps"]:
            inputs = step["files"] + [case+"/"+d for d in step["dependencies"].values()]
            last = node(case+"/"+step["id"], "binding", inputs)
        node("run:"+case+"@0.1.0", "run", [common, last])

    study, = read(REPLAY)["entries"]
    inputs = check(study["inputs_sha256_lf"])
    check(study["output_sha256_lf"])
    signoff = "research/reviews/G04.04.md"
    numeric = node("run:EI-0001@1", "run",
                   [*inputs, REPLAY, signoff, "research/evidence/G04.04/audit.json"])
    proof = node("proof:EI-0001/P@1", "binding",
                 ["docs/spec/feedback/gap-0001.json", "research/ecosystem/EI-0001/protocol.md",
                  signoff, "research/ecosystem/EI-0001/README.md"])
    node("conclusion:EI-0001/exclude-uniform-point@1", "conclusion", [numeric], [proof])
    node("view:EI-0001@1", "display", [numeric, "research/evidence/G04.04/split.html"])

    transport = node(read(PACKAGE)["id"], "binding",
                     [PACKAGE, *check(read(PACKAGE)["dependencies_sha256_lf"])])
    comparison = node("run:EI-0002@1", "run", [
        transport, "research/reviews/G06.05.md", "research/reviews/G06.03.md",
        "research/ecosystem/EI-0002/audit.py", "research/ecosystem/EI-0002/controls.py",
        "research/ecosystem/EI-0002/reference.py", "research/ecosystem/EI-0002/reply-review.md",
        "research/evidence/G06.05/confirmation.json",
    ])
    node("view:EI-0002@1", "display", [
        comparison, "research/evidence/G06.05/final.json", "research/evidence/G06.05/ports.html",
    ])
    return dict(format="harmony.consumers/1", revision=BASE, sources=sources, records=records)


if __name__ == "__main__":
    require(len(sys.argv) == 2, "supply the reviewed G02.05 resolver")
    generated = derive(Path(sys.argv[1]).resolve(strict=True))
    require(read(INDEX) == generated, "consumer graph mismatch")
    print(len(generated["sources"]), "sources and", len(generated["records"]), "records matched")
