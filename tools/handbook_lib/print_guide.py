"""A deterministic A4 reading path with standard PDF fonts and selectable text."""

from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase.pdfmetrics import Font


def guide(data):
    result = BytesIO()
    rev = data["rev"]
    for name, font in {
        "S": "Helvetica",
        "B": "Helvetica-Bold",
        "G": "Times-Roman",
        "I": "Times-Italic",
        "M": "Courier",
    }.items():
        fm.registerFont(Font(name, font, "WinAnsiEncoding"))
    W, H = A4
    c = canvas.Canvas(
        result, pagesize=A4, pageCompression=1, invariant=1, initialFontName="Helvetica"
    )
    c.setTitle("HARMONY | From inputs to evidence")
    c.setAuthor("HARMONY research handbook")
    ink = "#102D3D"
    sea = "#006D62"
    slate = "#465F6A"
    rule = "#C8D9D7"
    pale = "#EEF5F1"
    white = "#FFFFFF"
    mint = "#85E7D1"
    gold = "#F6C17C"
    rust = "#9E4526"
    gray = "#C9DAE2"
    L = 47
    R = W - L
    width = R - L

    def box(x, y, w, h, fill, rad=0):
        c.setFillColor(HexColor(fill))
        c.roundRect(x, H - y - h, w, h, rad, fill=1, stroke=0)

    def line(x, y, x2, y2, color=rule, th=0.7):
        c.setStrokeColor(HexColor(color))
        c.setLineWidth(th)
        c.line(x, H - y, x2, H - y2)

    def dot(x, y, r, color):
        c.setFillColor(HexColor(color))
        c.circle(x, H - y, r, fill=1, stroke=0)

    def text(x, y, s, font="S", size=11, color=ink, align="left", limit=None):
        extent = fm.stringWidth(s, font, size)
        if limit is not None and extent > limit:
            raise ValueError((s, extent, limit))
        if align == "right":
            x -= extent
        if align == "center":
            x -= extent / 2
        assert x > 0 and x + extent < W and y < H, (x, y, s)
        c.setFont(font, size)
        c.setFillColor(HexColor(color))
        c.drawString(x, H - y, s)
        return extent

    def para(y, s, x=L, w=width, size=12.4, color=ink, lead=18, font="S"):
        for row in simpleSplit(s, font, size, w):
            text(x, y, row, font, size, color)
            y += lead
        return y

    def url(x, y, s, path, col=sea, fs=10.4):
        n = text(x, y, s, "B", fs, col)
        line(x, y + 3, x + n, y + 3, col, 0.45)
        if path.startswith("#"):
            c.linkRect(
                "", path[1:], (x, H - y - 5, x + n, H - y + 12), relative=0, thickness=0
            )
        else:
            c.linkURL(
                path if path.startswith("https:") else data["remote"] + path,
                (x, H - y - 5, x + n, H - y + 12),
                relative=0,
                thickness=0,
            )

    def badge(x, y, s, color=sea):
        text(x, y, s.upper(), "M", 10.7, color)

    def mark(n, title):
        c.bookmarkPage("p" + str(n))
        c.addOutlineEntry(title, "p" + str(n))

    def head(n, topic, title):
        mark(n, title)
        text(L, 47, "H A R M O N Y", "B", 11.4, ink)
        text(
            R,
            47,
            "RESEARCH HANDBOOK    /    " + str(n).zfill(2),
            "M",
            10,
            slate,
            "right",
        )
        line(L, 62, R, 62)
        badge(L, 96, topic)
        text(L, 141, title, "G", 29, ink, limit=width)
        line(L, 784, R, 784)
        url(L, 807, "Contents", "#p1", sea, 9.5)
        text(L + 78, 807, data["date"] + "   /   " + rev[:12], "M", 9.8, slate)
        text(R, 807, f"{n:02d} / 06", "M", 10.5, slate, "right")

    def note(y, cap, body, h=99):
        box(L, y, width, h, pale, 10)
        badge(L + 17, y + 24, cap)
        bottom = para(y + 47, body, L + 17, width - 34, 11.8, ink, 16.3)
        assert bottom <= y + h + 6, (cap, bottom, y + h)

    def refs(pairs):
        x = L
        for label, path in pairs:
            url(x, 753, label, path)
            x += fm.stringWidth(label, "B", 10.4) + 20
        assert x <= R + 25
        c.showPage()

    mark(1, "From inputs to evidence")
    box(0, 0, W, H, ink)
    text(L, 57, "H A R M O N Y", "B", 15, mint)
    text(R, 57, "RESEARCH HANDBOOK   /   SHORT GUIDE", "M", 10.3, gray, "right")
    line(L, 79, R, 79, "#355260")
    text(L, 159, "From inputs", "G", 53, white)
    text(L, 218, "to evidence", "G", 53, white)
    para(
        267,
        "How much information does it take to predict a physical phenomenon?",
        L,
        453,
        18,
        gray,
        25,
        "G",
    )
    # Schematic of a graph joining independent inputs to two predictions.
    for j in range(3):
        left = 353 + 40 * j
        for right in [370] if j == 0 else [418] if j == 2 else [370, 418]:
            c.setStrokeColor(HexColor("#5E9A9F"))
            c.setLineWidth(1.7)
            c.bezier(78, H - left, 155, H - left, 156, H - right, 240, H - right)
        dot(75, left, 6, mint)
    for j, pos in enumerate((370, 418)):
        line(242, pos, 508, pos, "#6A97A3", 1.3)
        box(233, pos - 8, 16, 16, mint, 3)
        for k in range(10):
            dot(319 + 21 * k, pos, 3.8, gold if j and k % 3 == 1 else mint)
    line(L, 482, R, 482, "#355260")
    badge(L, 504, "In this edition", mint)
    text(
        L,
        524,
        "Selected studies only. The full chapter list, API and task history are in the HTML edition.",
        "S",
        10.5,
        gray,
    )
    for i, label in enumerate(
        [
            "What makes a decoder useful?",
            "How far does a cloud spread?",
            "Four energies, one blind spot",
            "What counts as evidence?",
            "Research source register",
        ]
    ):
        y = 557 + i * 39
        text(L, y, f"0{i + 2}", "M", 12, gold)
        url(L + 46, y, label, "#p" + str(i + 2), white, 13.4)
    text(
        L,
        762,
        "HARMONY · All rights reserved. Third-party notices and credits accompany the edition.",
        "S",
        10,
        gray,
    )
    text(L, 804, data["date"] + "   /   " + rev[:12], "M", 10.2, gray)
    text(R, 804, "01 / 06", "M", 10.5, gray, "right")
    c.showPage()

    head(2, "01   /   Research method", "What makes a decoder useful?")
    para(
        179,
        "A physical decoder is a calculation with explicit inputs and rules. Its value lies in showing what a prediction depends on and what would make it fail.",
    )
    for i, (k, title, body) in enumerate(
        [
            (
                "01",
                "SEED asks what must be supplied.",
                "Can a smaller set of independent inputs recover a measured quantity? A short expression may still contain the answer in its fitted coefficients.",
            ),
            (
                "02",
                "SEED-G maps the dependencies.",
                "A prediction needs equations, conditions and numerical inputs. A graph can reveal a missing premise even before a solver runs.",
            ),
            (
                "03",
                "HARMONY checks a consequence.",
                "Choose an observable, a reference and an error limit. Execute the calculation and retain both successful runs and counterexamples.",
            ),
        ]
    ):
        y = 272 + 105 * i
        if i < 2:
            line(L + 16, y + 12, L + 16, y + 92, rule, 1.7)
        dot(L + 16, y - 4, 15, sea)
        text(L + 16, y, k, "M", 10, white, "center")
        text(L + 53, y, title, "B", 14.5)
        para(y + 24, body, L + 53, width - 57, 11.7, slate, 16.5)
    note(
        569,
        "The inverse problem",
        "Following a calculation backwards may leave several explanations. The next experiment should measure something on which those explanations disagree.",
        105,
    )
    refs(
        [
            ("Project charter", "docs/VISION.md"),
            ("Research strategy", "docs/RESEARCH_STRATEGY.md"),
            ("Input audit", "research/seed-audit/README.md"),
        ]
    )

    head(3, "02   /   Free diffusion", "How far does a cloud spread?")
    para(
        179,
        "Consider particles moving freely along an unbounded line with no drift. We specify the root-mean-square displacement L from each starting point and the constant diffusivity D.",
    )
    box(L, 240, width, 97, ink, 11)
    text(L + 20, 277, "t = L² / (2D)", "I", 23, mint)
    text(
        L + 20,
        312,
        "At 2 micrometres and 1,000 µm²/s the elapsed time is 2 ms.",
        "S",
        12,
        white,
    )
    badge(L, 382, "Three synthetic calculations")
    for i, (label, v, col) in enumerate(
        zip(
            ["Reference", "Double the spread", "Double diffusivity"],
            data["times"],
            [ink, sea, "#46738A"],
        )
    ):
        y = 418 + i * 44
        text(L, y, label, "B", 11.6)
        box(L + 141, y - 11, 34 * v, 14, col, 2)
        text(L + 153 + 34 * v, y, ("%g ms" % v), "B", 11.5, col)
    line(L, 535, R, 535)
    para(
        566,
        "Twice the spread takes four times as long. Doubling only the diffusivity halves the time. These numbers describe a population. They cannot tell us when one particle first crossed a line.",
    )
    note(
        636,
        "What the graph leaves open",
        "Only 1 of 32 premise sets qualifies. The calculation still needs the spread, a value for diffusivity and the one-dimensional second-moment law.",
        91,
    )
    refs(
        [
            ("Graph and conditions", "research/interop/seed-g.md"),
            ("Numerical record", "research/evidence/G02.06/audit.json"),
            ("Review", "research/reviews/G02.06.md"),
        ]
    )

    head(4, "03   /   Hydrogen", "Four energies, one blind spot")
    para(
        179,
        "In an ideal hydrogen model with an infinitely heavy nucleus, each energy level depends on the same product of electron mass m and the squared fine-structure constant alpha.",
    )
    box(L, 241, width, 84, ink, 10)
    text(L + 18, 273, "If alpha doubles and m falls to one quarter...", "G", 16, white)
    text(L + 18, 303, "Energy levels stay fixed.", "B", 13, mint)
    text(L + 260, 303, "The Bohr radius doubles.", "B", 13, gold)
    badge(L, 365, "Compensated inputs   /   65 synthetic evaluations")
    for i, label in enumerate(["Four energies", "The same energies plus the radius"]):
        y = 401 + i * 78
        good = sum(flags[i] for flags in data["flags"])
        text(L, y, label, "B", 12)
        text(R, y, f"{good} / 65 matched", "B", 12, sea, "right")
        for j, pair in enumerate(data["flags"]):
            x = L + width / 65 * j
            if pair[i]:
                box(x, y + 12, 5.75, 22, sea)
            else:
                line(x + 0.5, y + 33, x + 5.4, y + 12, rust, 2)
    text(
        L,
        542,
        "Solid marks pass. Slanted marks miss the relative tolerance of 1e-8.",
        "S",
        11.4,
        slate,
    )
    para(
        583,
        "The Rydberg scale supplied energy information. Adjusting the mass hid an error in alpha. The radius exposed 32 failures.",
    )
    note(
        650,
        "Interpretation",
        "One input repeats. The experiment leaves independent prediction of a physical constant unresolved.",
        83,
    )
    refs(
        [
            ("Study and derivation", "research/experiments/R-GENERATOR/README.md"),
            ("Original protocol", "research/experiments/R-GENERATOR/protocol.md"),
            ("Review", "research/reviews/G10.03.md"),
        ]
    )

    head(5, "04   /   Limits of inference", "What counts as evidence?")
    para(
        179,
        "A change in a prediction can come from the physical system, the way we describe it or the way we observe it. A useful test separates those possibilities.",
    )
    text(L, 260, "A change of description", "G", 21)
    para(
        290,
        "A spread of 2 µm is the same as 2,000 nm. Converting the length multiplies its numerical value by 1,000. Diffusivity, measured in squared length per second, changes by a factor of one million. The predicted time stays at 2 ms.",
        color=slate,
    )
    line(L, 362, R, 362)
    text(L, 402, "A change in a model", "G", 21)
    para(
        432,
        "The simulated clock study kept the same readings after a consistent relabelling of states. Changing one coupling was different. Eight of 7,644 test configurations separated the rivals at an absolute probability allowance of 0.005. At 0.01 none did.",
        color=slate,
    )
    line(L, 519, R, 519)
    text(L, 557, "A missing observation", "G", 21)
    para(
        587,
        "In the battery study, one simulated 9 W policy had just 0.026 K of margin against its temperature criterion. The archived cells were tested at constant current. These records cannot verify the constant-power decision.",
        color=slate,
    )
    note(
        652,
        "Open question",
        "Which observation could distinguish the remaining alternatives under the original conditions and error allowance?",
        81,
    )
    refs(
        [
            ("Clock study", "research/experiments/R-TIME/README.md"),
            ("Battery evidence", "research/results/battery.md"),
            ("Original cell data", "research/ecosystem/EI-AMPERES/SOURCES.md"),
        ]
    )

    head(6, "05   /   Provenance", "Research source register")
    para(
        179,
        "The projects below develop independently. Each link opens the original file at its selected revision. The role links to the HARMONY study that used it.",
        size=12,
    )
    box(L, 224, width, 29, ink, 4)
    for x, t in [(L + 9, "REPOSITORY"), (L + 237, "COMMIT"), (L + 375, "ROLE")]:
        text(x, 243, t, "M", 10, white)
    for i, s in enumerate(data["sources"]):
        y = 275 + 24 * i
        name = s["project"]
        url(
            L + 9,
            y,
            name,
            "https://github.com/clickbytes/"
            + name
            + "/blob/"
            + s["commit"]
            + "/"
            + s["file"],
            sea,
            9.7,
        )
        text(L + 237, y, s["commit"][:12], "M", 10.4, slate)
        url(L + 375, y, s["use"].title(), s["record"], ink, 10)
        line(L, y + 7, R, y + 7)
    note(
        597,
        "Reading the record",
        "The Git links identify the files inspected. Scientific support is limited to the evidence in each study. A project may supply a method or an example without providing an executable law.",
        101,
    )
    refs(
        [
            ("Full source guide", "docs/RESEARCH_SOURCES.md"),
            ("Reviewed status", "STATUS.md"),
            ("Research questions", "HYPOTHESIS.md"),
        ]
    )
    c.save()
    return result.getvalue()
