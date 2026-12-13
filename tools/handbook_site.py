"""Prepare the static Pages branch locally. No credentials, network or Git writes."""

import argparse
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from handbook_lib.package import ROOT, encode, lf, load, require, sha, verify


def approval(path):
    item = load(path)
    require(
        set(item)
        == {"revision", "bundle_sha256", "reviewer", "disposition", "owner_scope"},
        "invalid publication record",
    )
    require(
        re.fullmatch("[0-9a-f]{40}", item["revision"])
        and re.fullmatch("[0-9a-f]{64}", item["bundle_sha256"]),
        "invalid publication identity",
    )
    require(
        item["disposition"] == "approved"
        and item["owner_scope"] == "handbook-only"
        and isinstance(item["reviewer"], str)
        and item["reviewer"].strip(),
        "publication requires handbook approval and review",
    )
    return item


def archive_state(site):
    require(
        site.resolve() == site.absolute() and site.resolve() != ROOT,
        "invalid site destination",
    )
    site.mkdir(parents=True, exist_ok=True)
    require(
        not any(p.is_symlink() or p.resolve() != p.absolute() for p in site.iterdir()),
        "redirected site path",
    )
    if (site / "archive.json").exists():
        state = load(site / "archive.json")
        require(state["format"] == "harmony.pages/1", "unknown site")
        keys = set(state["editions"])
        require(
            state["current"] in keys
            and {p.name for p in (site / "editions").iterdir()} == keys
            and {p.name for p in (site / "downloads").iterdir()}
            == {k + ".zip" for k in keys},
            "archive inventory differs",
        )
        for rev, record in state["editions"].items():
            require(re.fullmatch("[a-f0-9]{40}", rev), "invalid archived revision")
            path = site / "editions" / rev
            require(
                path.resolve() == path
                and (path / "index.html").is_file()
                and sha((path / "checksums.sha256").read_bytes())
                == record["bundle_sha256"],
                "missing previous edition",
            )
            require(
                sha((site / "downloads" / (rev + ".zip")).read_bytes())
                == record["zip_sha256"],
                "damaged download",
            )
            expected = {"checksums.sha256"}
            for line in (
                (path / "checksums.sha256").read_text(encoding="utf-8").splitlines()
            ):
                digest, name = line.split("  ", 1)
                require(name not in expected, "duplicate archived entry")
                expected.add(name)
                file = path / name
                require(
                    file.resolve() == file.absolute()
                    and file.resolve().is_relative_to(path)
                    and sha(file.read_bytes()) == digest,
                    "changed publication: " + name,
                )
            paths = list(path.rglob("*"))
            require(
                all(p.resolve() == p.absolute() for p in paths)
                and {p.relative_to(path).as_posix() for p in paths if p.is_file()}
                == expected,
                "archived edition inventory differs",
            )
        return state
    require(
        all(p.name == ".git" for p in site.iterdir()),
        "destination must be an empty Pages checkout",
    )
    return dict(format="harmony.pages/1", current=None, editions={}, history=[])


def navigation(site, state, rev, action):
    require(rev in state["editions"], "unknown archive revision")
    previous = state["current"]
    require(previous != rev, "already current")
    state["history"].append(dict(action=action, previous=previous, current=rev))
    state["current"] = rev
    links = []
    for key in sorted(state["editions"]):
        links.append(
            f'<li><a href="editions/{key}/">{key[:12]}</a> · <a href="downloads/{key}.zip">Offline ZIP</a> · <a href="editions/{key}/guide.pdf">PDF</a> · <a href="editions/{key}/checksums.sha256">Checksums</a></li>'
        )
    head = '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>HARMONY research handbook</title>'
    archive = (
        head
        + '<style>body{font:18px/1.6 system-ui;margin:9vw auto;padding:0 6vw;max-width:48rem;color:#102d3d}a{color:#006d62}</style><h1>HARMONY editions</h1><p><a href="./">Current handbook</a></p><ul>'
        + "".join(links)
        + "</ul><p>HARMONY-authored material. All rights reserved. Each edition includes its third-party notices.</p></html>"
    )
    url = f"editions/{rev}/"
    redirect = (
        head
        + f'<script>location.replace("{url}"+location.search+location.hash)</script><meta http-equiv="refresh" content="0;url={url}"><a href="{url}">Read the handbook</a></html>'
    )
    # Prepare a static tree for a single Git commit. Update the entry point last.
    with tempfile.TemporaryDirectory(dir=site) as tmp:
        for name, raw in [
            (".nojekyll", b""),
            (".gitattributes", b"* -text\n"),
            ("archive.json", encode(state)),
            ("archive.html", archive.encode()),
            ("index.html", redirect.encode()),
        ]:
            temp = Path(tmp) / name
            temp.write_bytes(raw)
            temp.replace(site / name)
    return state["history"][-1]


def install(site, bundle, record):
    decision = approval(record)
    rev = decision["revision"]
    digest = decision["bundle_sha256"]
    report = verify(bundle, digest)
    require(
        report["revision"] == rev and report["selection"] == "all",
        "approval does not cover this edition",
    )
    require(
        (bundle / "NOTICE.txt").read_bytes().startswith(b"HARMONY research handbook"),
        "missing notices",
    )
    state = archive_state(site)
    require(rev not in state["editions"], "immutable edition already present")
    editions = site / "editions"
    downloads = site / "downloads"
    editions.mkdir(exist_ok=True)
    downloads.mkdir(exist_ok=True)
    require(
        not (editions / rev).exists() and not (downloads / (rev + ".zip")).exists(),
        "target exists",
    )
    with tempfile.TemporaryDirectory(dir=site) as tmp:
        stage = Path(tmp) / rev
        shutil.copytree(bundle, stage)
        verify(stage, digest)
        output = Path(tmp) / (rev + ".zip")
        with ZipFile(output, "x") as z:
            for file in sorted(p for p in stage.rglob("*") if p.is_file()):
                info = ZipInfo(file.relative_to(stage).as_posix())
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                z.writestr(info, file.read_bytes(), compress_type=ZIP_DEFLATED)
        with ZipFile(output) as z:
            require(z.testzip() is None, "damaged zip")
        state["editions"][rev] = {
            "bundle_sha256": digest,
            "zip_sha256": sha(output.read_bytes()),
            "review_sha256": sha(lf(record)),
        }
        stage.rename(editions / rev)
        output.rename(downloads / output.name)
    return navigation(site, state, rev, "install")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", type=Path, required=True)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--bundle", type=Path)
    actions.add_argument("--rollback")
    parser.add_argument("--review", type=Path)
    args = parser.parse_args()
    site = args.site.absolute()
    if args.bundle:
        require(args.review, "missing independent review record")
        result = install(site, args.bundle.absolute(), args.review)
    else:
        result = navigation(site, archive_state(site), args.rollback, "rollback")
    print(json.dumps(result))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, KeyError, OSError) as exc:
        sys.exit(f"Publication refused: {exc}")
