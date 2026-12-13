"""Static offline reader. Only reviewed HARMONY exhibits may contain executable markup."""

from base64 import b64encode
import html
import json
from pathlib import PurePosixPath
import posixpath
import re
from urllib.parse import unquote, urlsplit

from bs4 import BeautifulSoup
from markdown_it import MarkdownIt

from .evidence import HERE, lf, load, require, sha
from .views import extra_pages

ALLOWED = set(
    "a article b blockquote br caption code dd del details div dl dt em figcaption figure h1 h2 h3 h4 h5 h6 hr i img kbd li mark ol p pre s small span strong sub summary sup table tbody td th thead tr ul".split()
)
ATTRS = {
    "a": {"href", "name", "id", "title"},
    "img": {"src", "alt", "title"},
    "code": {"class"},
    "ol": {"start"},
    "th": {"colspan", "rowspan"},
    "td": {"colspan", "rowspan"},
}
POLICY = "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'"


def category(p):
    for prefix, section in [
        ("research/reviews/", "Reviews"),
        ("research/iterations/", "Iterations"),
        ("research/protocols/", "Protocols"),
        ("research/evidence/", "Evidence"),
        ("research/experiments/", "Experiments"),
        ("research/ecosystem/", "Research exchange"),
        ("research/benchmarks/", "Benchmarks"),
        ("research/", "Research"),
        ("knowledge/", "Physics"),
        ("docs/", "Guides"),
        ("tests/", "Validation"),
    ]:
        if p.startswith(prefix):
            return section
    return "Project" if "/" not in p else "Implementation"


def slug(t):
    return re.sub(r"[^\w -]", "", t.lower()).replace(" ", "-")


def exhibits(root, names, remote, markdown, assets):
    # The reviewed list is closed. No auto-discovery of executable content.
    demos = {}
    result = {}
    for path in assets:
        if path.endswith(".html"):
            label = PurePosixPath(path)
            demos[path] = {"path": f"views/{label.parent.name}-{label.name}"}
    for path, info in demos.items():
        doc = BeautifulSoup(lf(root / path).decode(), "html.parser")
        info["title"] = doc.title.get_text(strip=True) if doc.title else path
        require(
            not doc.select("[src],base,iframe,object,form[action]"),
            path + " unsupported resource",
        )
        for a in doc.select("a[href]"):
            u = urlsplit(a["href"])
            if not u.path or u.scheme in ("https", "http"):
                continue
            require(not u.scheme and not u.netloc, path + " unexpected URL")
            dest = posixpath.normpath(
                posixpath.join(posixpath.dirname(path), unquote(u.path))
            )
            if dest + "/README.md" in markdown:
                dest += "/README.md"
            require(dest in names, f"{path}: unknown target {dest}")
            if dest in demos:
                a["href"] = "../" + demos[dest]["path"]
            elif dest in markdown:
                a["href"] = (
                    "../index.html#" + dest + ("|" + u.fragment if u.fragment else "")
                )
            else:
                a["href"] = remote + dest
                a["title"] = "Online source"
                a.append(" ↗")
        meta = doc.new_tag(
            "meta", attrs={"http-equiv": "Content-Security-Policy", "content": POLICY}
        )
        (doc.head or doc).insert(0, meta)
        content = str(doc)
        if path == "apps/cockpit/index.html":
            dest = {p: "../" + d["path"] for p, d in demos.items()}
            dest.update({p: "../index.html#" + p for p in markdown})
            helper = (
                "const urls="
                + json.dumps(dest, sort_keys=True)
                + ";const loc=p=>esc(urls[p]||"
                + json.dumps(remote)
                + "+p);"
            )
            content = content.replace(
                "const link=(path,label)", helper + "const link=(path,label)"
            )
            for x in ["path", "s.path"]:
                content = content.replace("../../'+esc(" + x + ")", "'+loc(" + x + ")")
        require(info["path"] not in result, "duplicate exhibit")
        result[info["path"]] = content.encode()
    return demos, result


def compile_reader(root, names, rev, date, dates, evidence, selection):
    assets = load(HERE / "assets.json")
    for path, digest in assets.items():
        require(
            path in names and sha(lf(root / path)) == digest,
            f"missing or changed reviewed graphic or exhibit: {path}",
        )
    remote = "https://github.com/clickbytes/HARMONY/blob/" + rev + "/"
    md = MarkdownIt("commonmark", {"html": True}).enable(["table", "strikethrough"])
    generated = {"docs/" + k: v for k, v in extra_pages(root).items()}
    markdown = sorted([f for f in names if f.endswith(".md")] + list(generated))
    demos, files = exhibits(root, names, remote, markdown, assets)
    figures = {
        p: "data:image/svg+xml;base64," + b64encode(lf(root / p)).decode()
        for p in assets
        if p.startswith("docs/figures/")
    }
    charts = {
        PurePosixPath(p).stem: lf(root / p).decode()
        for p in assets
        if p.startswith("tools/handbook_lib/diagrams/")
    }
    dirs = {str(f) for n in names for f in PurePosixPath(n).parents}
    missing, fragments, pages = [], [], {}
    for path in markdown:
        text = generated[path] if path in generated else lf(root / path).decode()
        soup = BeautifulSoup(md.render(text), "html.parser")
        for tag in soup.select(
            "script, iframe, object, style, form, embed, link, meta, base"
        ):
            tag.decompose()
        for tag in list(soup.find_all(True)):
            if tag.name not in ALLOWED:
                tag.unwrap()
                continue
            for attr in list(tag.attrs):
                if attr not in ATTRS.get(tag.name, set()):
                    del tag[attr]
        title = soup.h1.get_text(" ", strip=True) if soup.h1 else path
        if title == path or len(title) > 168:
            title = PurePosixPath(path).stem.replace("-", " ")
        ids = set()
        for h in soup.select("h1,h2,h3,h4,h5,h6"):
            init = slug(h.get_text())
            key, i = init, 0
            while key in ids:
                i += 1
                key = init + "-" + str(i)
            ids.add(key)
            h["id"] = key
        for img in soup.select("img[src]"):
            target = posixpath.normpath(
                posixpath.join(posixpath.dirname(path), img["src"])
            )
            if target in figures:
                img["src"] = figures[target]
            else:
                if not urlsplit(img["src"]).scheme:
                    missing.append((path, img["src"]))
                img.replace_with(img.get("alt", "External figure"))
        for link in soup.select("a[href]"):
            u = urlsplit(link["href"])
            if u.scheme in ("https", "http"):
                link["target"] = "_blank"
                link["rel"] = "noopener noreferrer"
                link["class"] = "external"
                continue
            if u.netloc or u.scheme:
                del link["href"]
                continue
            dest = (
                posixpath.normpath(
                    posixpath.join(posixpath.dirname(path), unquote(u.path))
                )
                if u.path
                else path
            )
            if dest + "/README.md" in markdown:
                dest += "/README.md"
            if dest in markdown:
                link["href"] = "#" + dest
                if u.fragment:
                    # The historical migration note used the earlier heading.
                    fragment = (
                        "file-contract"
                        if (dest, u.fragment)
                        == ("docs/MODEL_CONTRACT.md", "proposed-file-contract")
                        else u.fragment
                    )
                    link["href"] += "|" + fragment
                    fragments.append((path, dest, unquote(fragment)))
            elif dest in demos:
                link["href"] = demos[dest]["path"]
            elif dest in names or dest in dirs:
                link["href"] = (
                    remote.replace("/blob/", "/tree/") + dest
                    if dest in dirs
                    else remote + dest
                )
                if u.fragment:
                    link["href"] += "#" + u.fragment
                link["target"] = "_blank"
                link["rel"] = "noopener"
                link["class"] = "external"
                link["title"] = "Original source on GitHub · internet required"
            else:
                missing.append((path, link["href"]))
        for table in soup.select("table"):
            table.wrap(soup.new_tag("div", attrs={"class": "tablewrap"}))
        for elem in soup.select("code.language-mermaid"):
            key = sha(elem.get_text().strip().encode())
            require(key in charts, f"{path}: missing diagram {key}")
            svg = charts[key]
            fig = soup.new_tag(
                "img",
                attrs={
                    "class": "flow",
                    "alt": "Flowchart for "
                    + title
                    + ". Its source is available below.",
                    "src": "data:image/svg+xml;base64,"
                    + b64encode(svg.encode()).decode(),
                },
            )
            view = soup.new_tag("details")
            caption = soup.new_tag("summary")
            caption.string = "Diagram source"
            elem.parent.insert_before(fig)
            elem.parent.wrap(view)
            view.insert(0, caption)
        if soup.h1:
            soup.h1.name = "h1"
        else:
            heading = soup.new_tag("h1")
            heading.string = title
            soup.insert(0, heading)
        pages[path] = dict(
            date=dates.get(path, date),
            title=title,
            body=str(soup),
            section=category(path),
            text=" ".join(soup.stripped_strings),
        )

    broken = [
        (f, p, k)
        for f, p, k in fragments
        if f'id="{html.escape(k)}"' not in pages[p]["body"]
        and f'name="{html.escape(k)}"' not in pages[p]["body"]
    ]
    require(
        not missing and not broken,
        f"unresolved destinations {missing[:5]} sections {broken[:5]}",
    )
    graph = load(root / "research/graph-plan.json")
    state = load(root / "research/task-state.json")
    tasks = []
    for item in graph["tasks"]:
        record = state["tasks"].get(item["id"], {})
        tasks.append(
            dict(
                id=item["id"],
                title=item["title"],
                scope=item["scope"],
                owner=item["owner"],
                needs=item["depends_on"],
                question=item["action"],
                gate=item["acceptance"],
                status=record.get("status", item["status"]),
                review=record.get("review_ref"),
                outcome=record.get("outcome"),
            )
        )
    sources = load(root / "registry/research-submodules.json")["sources"]
    require(all(s["record"] in pages for s in sources), "missing source record")
    require(
        all(not t["review"] or t["review"] in pages for t in tasks),
        "missing task review",
    )
    data = dict(
        rev=rev,
        date=date,
        pages=pages,
        demos=demos,
        tasks=tasks,
        sources=sources,
        remote=remote,
        selection=selection,
        **evidence,
    )
    payload = json.dumps(
        data, ensure_ascii=False, separators=(",", ":"), sort_keys=True
    ).replace("<", "\\u003c")
    # Keep case order in arrays. Display collections in path order.
    reader = (
        lf(HERE / "reader.html.in")
        .decode()
        .replace("__POLICY__", POLICY)
        .replace("__DATA__", payload)
    )
    files["index.html"] = reader.encode()
    return data, files
