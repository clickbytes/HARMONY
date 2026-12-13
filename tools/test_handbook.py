"""Regression checks for the handbook's evidence boundary. No network or source mutations."""

import copy
from decimal import Decimal
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import json
from handbook_lib import evidence as e
from handbook_lib import package as pkg


class Evidence(unittest.TestCase):
    def setUp(self):
        self.h = e.load(pkg.ROOT / e.SCORES, precise=True)
        self.d = e.load(pkg.ROOT / e.AUDIT, precise=True)

    def test_pins_and_counts(self):
        data = e.chapters(pkg.ROOT)
        self.assertEqual(list(map(sum, zip(*data["flags"]))), [65, 33])
        self.assertEqual(data["times"], [2, 8, 1])
        self.assertEqual([x["mask"] for x in data["controls"] if x["exit"] == 0], [31])

    def test_bad_rows(self):
        rows = self.h["modes"]["compensated"]["scores"]
        for key, bad in [
            ("levels_ok", False),
            ("joint_ok", True),
            ("numeric", Decimal("NaN")),
            ("radius", Decimal("-1")),
            ("energy", Decimal("Infinity")),
        ]:
            with self.subTest(key=key):
                original = rows[1][key]
                rows[1][key] = bad
                with self.assertRaisesRegex(ValueError, "case 1"):
                    e.hydrogen(self.h)
                rows[1][key] = original
        rows.pop()
        with self.assertRaisesRegex(ValueError, "65 evaluations"):
            e.hydrogen(self.h)

    def test_wrong_provider_and_stale_review(self):
        entries = e.load(e.HERE / "chapters.json")
        with tempfile.TemporaryDirectory() as d:
            for field in ("provider", "digest", "outside"):
                test = copy.deepcopy(entries)
                item = test[e.HYDROGEN]
                if field == "provider":
                    item["provider"] = "lookup"
                if field == "digest":
                    item["sha256_lf"]["research/reviews/G10.03.md"] = "0" * 64
                if field == "outside":
                    item["sha256_lf"]["../outside"] = "0" * 64
                p = Path(d) / "pins.json"
                p.write_text(json.dumps(test), encoding="utf-8")
                with self.assertRaises(ValueError):
                    e.chapters(pkg.ROOT, p)

    def test_no_silent_duplicates_or_nan(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "bad.json"
            for value in ('{"x":0,"x":1}', '{"x":NaN}'):
                p.write_text(value, encoding="utf8")
                with self.assertRaises(ValueError):
                    e.load(p)

    def test_all_missing_premises(self):
        for row in self.d["premise_controls"]:
            row["exit"] ^= 2
            with self.assertRaisesRegex(ValueError, "mask"):
                e.diffusion(self.d)
            row["exit"] ^= 2
        self.d["ledgers"]["diffusion"]["actual_ports"][0]["unit"] = "nm"
        with self.assertRaisesRegex(ValueError, "SI conversion"):
            e.diffusion(self.d)

    def test_output_collision(self):
        with (
            tempfile.TemporaryDirectory() as d,
            patch.object(pkg, "current", return_value="a" * 40),
        ):
            with self.assertRaisesRegex(ValueError, "already exists"):
                pkg.build(Path(d), "all")


@unittest.skipUnless(
    all(
        importlib.util.find_spec(m)
        for m in ["bs4", "markdown_it", "reportlab", "pypdf"]
    ),
    "install handbook requirements",
)
class Reader(unittest.TestCase):
    def test_sections_and_active_markup(self):
        from handbook_lib.render import compile_reader
        from handbook_lib.views import extra_pages

        names = set(pkg.git("ls-files").splitlines())
        pages = extra_pages(pkg.ROOT)
        for link in ("missing-chapter.md", "HANDBOOK.md#fake-anchor", "absent.svg"):
            pages["test.md"] = f"# Test\n\n[Missing]({link})"
            with patch("handbook_lib.render.extra_pages", return_value=pages):
                with self.assertRaisesRegex(ValueError, "unresolved"):
                    compile_reader(pkg.ROOT, names, "a" * 40, "", {}, {}, "all")
        pages["test.md"] = (
            '# Test\n\n<script>bad()</script>\n\n<a onclick="bad()" href="javascript:bad()">Bad</a>'
        )
        with patch("handbook_lib.render.extra_pages", return_value=pages):
            data, _ = compile_reader(pkg.ROOT, names, "a" * 40, "", {}, {}, "all")
        body = data["pages"]["docs/test.md"]["body"]
        self.assertNotIn("bad()", body)
        self.assertNotIn("<script", body)

    def test_missing_diagram(self):
        from handbook_lib.render import compile_reader

        names = set(pkg.git("ls-files").splitlines())
        names.remove(
            next(n for n in names if n.startswith("tools/handbook_lib/diagrams/"))
        )
        with self.assertRaisesRegex(ValueError, "graphic"):
            compile_reader(pkg.ROOT, names, "a" * 40, "", {}, {}, "all")

    def test_portable_and_tamper(self):
        files, _ = pkg.make("all")
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "original"
            for name, data in files.items():
                target = out / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
            moved = out.rename(Path(d) / "relocated copy")
            digest = e.sha(files["checksums.sha256"])
            self.assertEqual(pkg.verify(moved, digest)["print_pages"], 6)
            with self.assertRaisesRegex(ValueError, "unreviewed"):
                pkg.verify(moved, "0" * 64)
            (moved / "index.html").write_bytes(b"tamper")
            with self.assertRaisesRegex(ValueError, "checksum"):
                pkg.verify(moved)

    def test_publication_requires_review_and_preserves_history(self):
        from handbook_site import install, navigation, archive_state

        files, report = pkg.make("all")
        with tempfile.TemporaryDirectory() as d:
            base = Path(d).resolve()
            bundle = base / "bundle"
            site = base / "site"
            record = base / "review.json"
            for name, data in files.items():
                target = bundle / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
            approval = dict(
                revision=report["revision"],
                bundle_sha256=e.sha(files["checksums.sha256"]),
                reviewer="test reviewer",
                disposition="pending",
                owner_scope="handbook-only",
            )
            record.write_bytes(pkg.encode(approval))
            with self.assertRaisesRegex(ValueError, "approval"):
                install(site, bundle, record)
            approval["disposition"] = "approved"
            record.write_bytes(pkg.encode(approval))
            install(site, bundle, record)
            with self.assertRaisesRegex(ValueError, "immutable"):
                install(site, bundle, record)
            state = archive_state(site)
            first = state["current"]
            with self.assertRaisesRegex(ValueError, "unknown"):
                navigation(site, state, "0" * 40, "rollback")
            # Exercise the pointer in isolation. No second edition is attributed to the project.
            state["current"] = "0" * 40
            navigation(site, state, first, "rollback")
            self.assertEqual(archive_state(site)["current"], first)
            self.assertEqual(
                (site / "editions" / first / "index.html").read_bytes(),
                files["index.html"],
            )
            extra = site / "editions" / first / "extra.html"
            extra.write_text("unreviewed", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "inventory differs"):
                archive_state(site)
            extra.unlink()
            (site / "editions" / first / "guide.pdf").write_bytes(b"tamper")
            with self.assertRaisesRegex(ValueError, "changed publication"):
                archive_state(site)
