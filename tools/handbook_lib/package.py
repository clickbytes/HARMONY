"""Build a relocatable bundle from one tree. Verify before moving into place."""

from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import re
import subprocess
import sys
import platform
from importlib.metadata import version
from html.parser import HTMLParser
from urllib.parse import urlsplit
import posixpath

from .evidence import (
    HERE,
    HYDROGEN,
    DIFFUSION,
    chapters,
    lf,
    load,
    require,
    sha,
    unique,
)

ROOT = HERE.parents[1]
EDITIONS = ("all", HYDROGEN, DIFFUSION)
META = {
    "manifest.json",
    "checksums.sha256",
    "verification.json",
    "NOTICE.txt",
    "index.html",
}
RIGHTS = "HARMONY-authored material. All rights reserved."
NOTICES = (
    "applications/amperes/reference/NOTICE.md",
    "research/ecosystem/EI-AMPERES/SOURCES.md",
    "adapters/seed_g/upstream/LICENSE",
    "adapters/matter/upstream/LICENSE",
)


def git(*args):
    return (
        subprocess.check_output(
            ["git", "--no-replace-objects", *args],
            cwd=ROOT,
            timeout=60,
            env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_TERMINAL_PROMPT": "0"},
        )
        .decode("utf8")
        .strip()
    )


def records():
    # Fixed local readers only. No commands from study definitions or imported sources.
    for command in [
        ["tools/graph_plan.py", "--validate"],
        [
            "tools/graph_plan.py",
            "--state",
            "research/task-state.json",
            "--events",
            "research/task-events.jsonl",
            "--validate",
        ],
        ["tools/check_submodules.py"],
        ["apps/cockpit/report.py"],
        ["tools/compare_consumers.py"],
    ]:
        args = [sys.executable, "-B"]
        if command[0].startswith("apps/"):
            args.append("-I")
        p = subprocess.run(
            args + command,
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=90,
        )
        require(
            not p.returncode,
            command[0] + " failed: " + p.stdout.decode(errors="replace")[-600:],
        )


def current():
    require(
        not git(
            "status", "--porcelain", "--untracked-files=no", "--ignore-submodules=all"
        ),
        "Build requires clean tracked files. Use check for staged work.",
    )
    return git("rev-parse", "HEAD")


def history():
    dates = {}
    stamp = ""
    for line in git(
        "log", "--no-renames", "--format=@%cs", "--name-only", "--", "*.md"
    ).splitlines():
        if line.startswith("@"):
            stamp = line[1:]
        elif line:
            dates.setdefault(line, stamp)
    return dates


def notice(rev):
    msg = f"""HARMONY research handbook
https://github.com/clickbytes/HARMONY/tree/{rev}
{RIGHTS}
This permission to publish the handbook leaves the software license unchanged.
Third-party materials remain under their respective terms. Source references
do not transfer authorship. Repository checkouts, external code, raw datasets
and system fonts are excluded. Diagrams are rendered from HARMONY diagrams
using Mermaid 11.12.0. No Mermaid runtime is included.
The battery exhibit adapts the cited CC BY 4.0 observations. Its transformations
and the PyBaMM notice follow. The SEED-G and MATTER fixtures are CC0.
"""
    return (
        msg + "".join("\n\n" + p + "\n" + lf(ROOT / p).decode("utf8") for p in NOTICES)
    ).encode()


def encode(value):
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False)
        + "\n"
    ).encode()


def digest_map(items):
    return {path: sha(data) for path, data in sorted(items.items())}


def checksums(files):
    return "".join(
        f"{digest}  {path}\n" for path, digest in digest_map(files).items()
    ).encode()


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and "href" in attrs:
            self.links.append(attrs["href"])
        if "src" in attrs:
            require(attrs["src"].startswith("data:"), "unbundled resource")


def inspect_files(files, rev, selection):
    from bs4 import BeautifulSoup

    page = BeautifulSoup(files["index.html"].decode(), "html.parser")
    data = json.loads(page.select_one("#data").string, object_pairs_hook=unique)
    require(data["rev"] == rev and data["selection"] == selection, "edition identity")
    for key, want in chapters(ROOT).items():
        require(data[key] == want, "chapter data mismatch: " + key)
    require(
        RIGHTS.encode() in files["NOTICE.txt"] and rev.encode() in files["NOTICE.txt"],
        "missing rights or revision",
    )
    pages = data["pages"]
    for p in [
        "docs/HANDBOOK.md",
        "docs/developer.md",
        "docs/lineage.md",
        "research/reviews/G10.03.md",
        "research/reviews/G02.06.md",
    ]:
        require(p in pages, "missing page " + p)
    exhibits = {v["path"] for v in data["demos"].values()}
    require(
        exhibits == {p for p in files if p.startswith("views/")},
        "exhibit inventory differs",
    )
    for p in exhibits:
        parser = Links()
        parser.feed(files[p].decode())
        for href in parser.links:
            u = urlsplit(href)
            if u.scheme in ("https", "http"):
                continue
            path = posixpath.normpath("views/" + u.path)
            require(
                not u.netloc and not u.scheme and (not u.path or path in files),
                f"{p}: broken exhibit link {href}",
            )
    report = dict(
        revision=rev,
        selection=selection,
        pages=len(pages),
        exhibits=len(exhibits),
        diagrams=sum(d["body"].count('class="flow"') for d in pages.values()),
        tasks=len(data["tasks"]),
        sources=len(data["sources"]),
        hydrogen=[sum(col) for col in zip(*data["flags"])],
        diffusion_ms=data["times"],
        scope="Recorded cases and structural checks. No empirical validation.",
    )
    if selection == "all":
        from pypdf import PdfReader

        pdf = PdfReader(BytesIO(files["guide.pdf"]), strict=True)
        require(len(pdf.pages) == 6 and len(pdf.outline) == 6, "print page count")
        for i, p in enumerate(pdf.pages):
            text = p.extract_text()
            require(
                len(text) > 160 and rev[:12] in text, f"print page {i + 1} revision"
            )
            if i == 2:
                for t in data["times"]:
                    require(f"{t} ms" in text, "print time mismatch")
                require(
                    "1 of 32" in text and "µm²/s" in text, "print diffusion context"
                )
            if i == 3:
                for v in report["hydrogen"]:
                    require(f"{v} / 65 matched" in text, "print count mismatch")
                require(
                    "1e-8" in text and "32 failures" in text and "SYNTHETIC" in text,
                    "print tolerance or scope",
                )
            if i == 4:
                require("cannot verify" in text, "missing unresolved observation")
            for annotation in p.get("/Annots", []):
                url = annotation.get_object().get("/A", {}).get("/URI", "")
                if url:
                    require(
                        url.startswith("https://github.com/clickbytes/"),
                        "print source URL",
                    )
                    if "/HARMONY/" in url:
                        require(
                            url.startswith(data["remote"]), "unversioned print source"
                        )
        report["print_pages"] = len(pdf.pages)
    return report


def make(selection):
    from .render import compile_reader

    records()
    rev = git("rev-parse", "HEAD")
    date = git("show", "-s", "--format=%cs", rev)
    names = set(git("ls-files", "-z").rstrip("\0").split("\0"))
    for name in names:
        require((ROOT / name).resolve() == ROOT / name, "redirected source: " + name)
    evidence = chapters(ROOT)
    data, files = compile_reader(ROOT, names, rev, date, history(), evidence, selection)
    files["NOTICE.txt"] = notice(rev)
    if selection == "all":
        from .print_guide import guide

        files["guide.pdf"] = guide(data)
    report = inspect_files(files, rev, selection)
    files["verification.json"] = encode(report)
    packages = [
        "beautifulsoup4",
        "markdown-it-py",
        "mdurl",
        "soupsieve",
        "typing_extensions",
    ]
    if selection == "all":
        packages += ["pypdf", "reportlab", "pillow", "charset-normalizer"]
    state = load(ROOT / "research/task-state.json")
    metadata = dict(
        format="harmony.handbook/1",
        commit=rev,
        date=date,
        selection=selection,
        graph=state["graph_revision"],
        source_tree=git("rev-parse", "HEAD^{tree}"),
        ledger_sha256_lf=sha(lf(ROOT / "research/task-events.jsonl")),
        state_sha256_lf=sha(lf(ROOT / "research/task-state.json")),
        chapters=evidence["chapters"],
        tools={p: version(p) for p in packages},
        python=platform.python_version(),
        fonts=["Helvetica", "Times-Roman", "Courier"],
        diagrams="Mermaid 11.12.0, pre-rendered",
        rights=RIGHTS,
        included=["handbook", "API", "lineage", "task status", "exhibits"]
        + (["short PDF"] if selection == "all" else []),
        excluded=[
            "raw datasets",
            "partner checkouts",
            "native binaries",
            "remote sources",
        ],
        licenses=["NOTICE.txt", *NOTICES],
        assets=load(HERE / "assets.json"),
        files=digest_map(files),
    )
    files["manifest.json"] = encode(metadata)
    files["checksums.sha256"] = checksums(files)
    return files, report


def verify(directory, expected=None):
    require(
        directory.is_dir() and directory.resolve() == directory.absolute(),
        "missing or redirected bundle",
    )
    paths = list(directory.rglob("*"))
    for p in paths:
        require(
            p.resolve() == p.absolute() and (p.is_file() or p == directory / "views"),
            f"invalid bundle path {p}",
        )
    files = {
        p.relative_to(directory).as_posix(): p.read_bytes()
        for p in paths
        if p.is_file()
    }
    checksum = files.pop("checksums.sha256")
    require(checksum == checksums(files), "bundle checksum mismatch")
    if expected is not None:
        require(sha(checksum) == expected, "unreviewed bundle digest")
    manifest = json.loads(files.pop("manifest.json"), object_pairs_hook=unique)
    rev = manifest["commit"]
    require(
        manifest["format"] == "harmony.handbook/1"
        and re.fullmatch("[a-f0-9]{40}", rev),
        "invalid revision",
    )
    selection = manifest["selection"]
    require(selection in EDITIONS, "unknown edition")
    allowed = (META - {"manifest.json", "checksums.sha256"}) | (
        {"guide.pdf"} if selection == "all" else set()
    )
    require(
        {k for k in files if not k.startswith("views/")} == allowed,
        "unexpected bundle file",
    )
    require(digest_map(files) == manifest["files"], "manifest digests differ")
    require(
        manifest["chapters"] == load(HERE / "chapters.json")
        and manifest["assets"] == load(HERE / "assets.json"),
        "unreviewed chapter or asset pins",
    )
    report = inspect_files(files, rev, selection)
    require(files["verification.json"] == encode(report), "verification report differs")
    return dict(
        report,
        bundle_sha256=sha(checksum),
        bytes=sum(p.stat().st_size for p in paths if p.is_file()),
    )


def build(out, selection):
    rev = current()
    require(not out.exists(), f"destination already exists: {out}")
    files, _ = make(selection)
    out.parent.mkdir(parents=True, exist_ok=True)
    require(out.parent.resolve() == out.parent.absolute(), "redirected output parent")
    with TemporaryDirectory(dir=out.parent, prefix=".building-") as tmp:
        stage = Path(tmp) / "candidate"
        for name, value in files.items():
            dest = stage / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(value)
        report = verify(stage)
        require(current() == rev == report["revision"], "checkout changed during build")
        require(not out.exists(), "destination appeared during build")
        stage.rename(out)
    return report
