"""HARMONY desktop workbench for one synthetic closed pair. No server or browser."""
import argparse
from pathlib import Path
import subprocess
import sys
import tkinter as tk
from tkinter import ttk
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
from session import DEFAULT_CLI, FIELDS, ROOT, Session, parameters, source

INK, DIM, PAPER, LINE = "#142f37", "#546b70", "#edf3f2", "#d9e4e3"
TEAL, AMBER, ALERT, WHITE = "#006d65", "#b74716", "#a22c33", "#ffffff"
FACE = "Segoe UI" if sys.platform == "win32" else "TkDefaultFont"


def label(parent, text="", size=14, color=INK, bold=False, **options):
    return tk.Label(parent, text=text, fg=color, bg=parent["bg"], anchor="w", padx=0, pady=0,
                    font=(FACE, -size, "bold" if bold else "normal"), **options)


def button(parent, text, action, primary=False):
    return tk.Button(parent, text=text, command=action, cursor="hand2", relief="flat", border=0,
                     padx=15, pady=9, bg=TEAL if primary else PAPER, fg=WHITE if primary else INK,
                     font=(FACE, -14, "bold"), activebackground=INK, activeforeground=WHITE)


class Plot(tk.Canvas):
    """Select actual observations only. Lines connect adjacent samples without smoothing."""
    def __init__(self, parent, select):
        super().__init__(parent, bg=WHITE, height=235, width=400, highlightthickness=0)
        self.rows = ()
        self.index, self.select = 30, select
        self.bind("<Configure>", self.draw)
        self.bind("<Button-1>", self.pick)
        self.bind("<B1-Motion>", self.pick)

    def pick(self, event):
        if self.rows:
            i = round(30 * (event.x - 87) / max(1, self.winfo_width() - 109))
            self.select(min(30, max(0, i)))

    def draw(self, event=None):
        self.delete("all")
        width, height = self.winfo_width(), self.winfo_height()
        if not self.rows:
            self.create_text(width/2, height/2, text="Run and verify to see the samples.",
                             fill=DIM, font=(FACE, -15))
            return
        left, right, top, bottom = 87, width - 22, 18, height - 31
        peak = max(max(row[1:]) for row in self.rows) or 1
        x = lambda i: left + (right-left)*i/30
        y = lambda n: bottom - (bottom-top)*(n/peak)
        for i in range(5):
            n = peak * (i / 4)
            self.create_line(left, y(n), right, y(n), fill=LINE)
            self.create_text(left-10, y(n), anchor="e", text=f"{n:.3g}", font=(FACE, -12), fill=DIM)
        for t in range(0, 31, 5):
            self.create_text(x(t), bottom+17, text=f"{t} s", fill=DIM, font=(FACE, -12))
        self.create_line(x(self.index), top, x(self.index), bottom, dash=(3, 3), fill=DIM)
        for slot, color in [(1, TEAL), (2, AMBER)]:
            points = [(x(t), y(row[slot])) for t, row in enumerate(self.rows)]
            self.create_line(*points, fill=color, width=3, tags=f"series{slot}",
                             dash=(8, 4) if slot == 2 else None)
            for i, (px, py) in enumerate(points):
                r = 5 if i == self.index else 2
                self.create_oval(px-r, py-r, px+r, py+r, fill=color,
                                 outline=WHITE if r == 5 else color, tags=f"samples{slot}")


class Workbench:
    def __init__(self, window, session):
        self.window, self.session, self.record = window, session, None
        self.fields, self.entries = {}, {}
        window.title("HARMONY   /   Exchange workbench")
        window.geometry("1130x730")
        window.minsize(975, 660)
        window.configure(bg=PAPER)
        header = tk.Frame(window, bg=INK, padx=24, pady=15)
        header.pack(fill="x")
        mark = tk.Canvas(header, bg=INK, highlightthickness=0, width=42, height=30)
        mark.pack(side="left")
        for dx, color in [(0, "#88e0c9"), (12, "#ffb78d")]:
            mark.create_oval(2+dx, 4, 24+dx, 26, outline=color, width=3)
        label(header, "HARMONY", 18, WHITE, True).pack(side="left", padx=8)
        label(header, " /   Exchange workbench", 16, "#c8dcdb").pack(side="left")
        label(header, "SYNTHETIC    /    CPU    /    OFFLINE", 12, "#96e7d2", True).pack(side="right")

        self.message = label(window, size=14, bold=True, width=1)
        self.message.pack(side="bottom", fill="x", padx=24, pady=(0, 15))
        body = tk.Frame(window, bg=PAPER)
        body.pack(fill="both", expand=True, padx=21, pady=17)
        left = tk.Frame(body, bg=WHITE, padx=21, pady=17)
        left.pack(side="left", fill="y", padx=(0, 14))
        right = tk.Frame(body, bg=WHITE, padx=21, pady=17)
        right.pack(side="left", fill="both", expand=True)
        self._editor(left)
        self._results(right)
        self.baseline = parameters(source())
        self.load(self.baseline)
        window.bind("<Control-Return>", lambda _: self.submit())
        window.bind("<Left>", lambda e: self.step(e, -1))
        window.bind("<Right>", lambda e: self.step(e, 1))
        self.submit()

    def _editor(self, box):
        label(box, "01    SCENARIO", 12, TEAL, True).pack(anchor="w")
        label(box, "Closed pair", 25, bold=True).pack(anchor="w", pady=(5, 2))
        label(box, "exchange   /   closed_pair/1", 13, DIM).pack(anchor="w")
        label(box, "harmony.scenario/1-draft", 12, DIM).pack(anchor="w")
        for title, keys, captions in (
            ("Initial stocks   ·   mol", FIELDS[:2], ("A", "B")),
            ("Rate constants   ·   1/s", FIELDS[2:], ("A → B", "B → A")),
        ):
            label(box, title, 14, bold=True).pack(anchor="w", pady=(18, 5))
            pair = tk.Frame(box, bg=WHITE)
            pair.pack(fill="x")
            for i, key in enumerate(keys):
                column = tk.Frame(pair, bg=WHITE)
                column.pack(side="left", padx=(0 if not i else 13, 0), fill="x", expand=True)
                label(column, captions[i], 13, TEAL if not i else AMBER, True).pack(anchor="w")
                self.fields[key] = tk.StringVar(box)
                entry = tk.Entry(column, textvariable=self.fields[key], width=11, bg="#f6f9fa",
                                 font=("Consolas", -17), fg=INK, relief="flat", borderwidth=7,
                                 highlightthickness=1, highlightbackground=LINE, highlightcolor=TEAL)
                entry.pack(fill="x", pady=(2, 0))
                self.entries[key] = entry
                self.fields[key].trace_add("write", self.dirty)

        label(box, "Fixed observation schedule", 14, bold=True).pack(anchor="w", pady=(18, 3))
        label(box, "0–30 s   /   every 1 s   /   31 samples", 13, DIM).pack(anchor="w")
        label(box, "Closed, well mixed, constant rates", 13, DIM).pack(anchor="w", pady=(2, 16))
        self.run_button = button(box, "Run and verify", self.submit, primary=True)
        self.run_button.pack(fill="x", pady=(0, 7))
        self.reset_button = button(box, "Reset inputs", lambda: self.load(self.baseline))
        self.reset_button.pack(fill="x")
        label(box, "Ctrl + Enter runs a new case.", 12, DIM).pack(anchor="center", pady=(8, 0))

    def _results(self, box):
        top = tk.Frame(box, bg=WHITE)
        top.pack(fill="x")
        label(top, "02    SAVED RUNS", 12, TEAL, True).pack(side="left")
        self.check_button = button(top, "Replay", self.recheck)
        self.check_button.pack(side="right")
        self.history = ttk.Combobox(top, state="readonly", width=25, font=(FACE, -14))
        self.history.pack(side="right", padx=10)
        self.history.bind("<<ComboboxSelected>>", lambda _: self.recheck())
        self.verdict = label(box, size=23, bold=True)
        self.verdict.pack(fill="x", pady=(12, 0))
        self.identity = label(box, size=13, color=DIM)
        self.identity.pack(fill="x", pady=(3, 5))
        stats = tk.Frame(box, bg="#f3f8f7", padx=14, pady=9)
        stats.pack(fill="x", pady=(8, 5))
        self.values = []
        for title, color in (("Stock A   /   mol", TEAL), ("Stock B   /   mol", AMBER), ("Time   /   s", INK)):
            panel = tk.Frame(stats, bg=stats["bg"])
            panel.pack(side="left", fill="x", expand=True)
            label(panel, title, 13, color, True).pack(anchor="w")
            v = label(panel, size=19, color=color, bold=True)
            v.pack(anchor="w")
            self.values.append(v)
        footer = tk.Frame(box, bg=WHITE)
        footer.pack(side="bottom", fill="x", pady=(12, 0))
        self.copy = button(footer, "Copy run path", self.copy_path)
        self.copy.pack(side="right")
        self.balance = label(footer, size=13, color=INK, bold=True)
        self.balance.pack(fill="x")
        label(footer, "Exact replay only. No empirical calibration.", 12, DIM).pack(fill="x")
        self.scale = tk.Scale(box, from_=0, to=30, orient="horizontal", showvalue=False, width=8,
                              sliderlength=19, relief="flat", bd=0, highlightthickness=0,
                              bg=TEAL, activebackground=INK, troughcolor=LINE,
                              command=lambda value: self.select(int(value)))
        self.scale.pack(side="bottom", fill="x", padx=(77, 12))
        self.plot = Plot(box, self.select)
        self.plot.pack(fill="both", expand=True, pady=(6, 0))

    def load(self, fields):
        for key in FIELDS:
            self.fields[key].set(fields[key])

    def dirty(self, *_):
        self.record = None
        self.verdict.config(text="Draft", fg=DIM)
        self.identity.config(text="The saved runs above stay unchanged.")
        self.message.config(text="Edit the inputs, then run to obtain a new result.", fg=DIM)
        self.balance.config(text="No balance reported")
        self.plot.rows = ()
        self.plot.draw()
        self.scale.config(state="disabled")
        self.copy.config(state="disabled")
        self.check_button.config(state="normal" if self.session.history else "disabled")
        for value in self.values:
            value.config(text="—")

    def perform(self, operation):
        self.dirty()
        self.message.config(text="Checking the input and replaying through the local Rust CLI…", fg=DIM)
        self.window.update_idletasks()
        try:
            run = operation()
        except (ValueError, KeyError, OSError, subprocess.SubprocessError) as err:
            self.verdict.config(text="Verification refused", fg=ALERT)
            self.identity.config(text="Results withheld. Select a saved run to check it again.")
            self.message.config(text=(str(err) or "Operation failed.").splitlines()[0][:115], fg=ALERT)
            return
        self.load(parameters(run.raw))
        self.record = run
        self.plot.rows = run.rows
        names = [f"{i:02}   {'Baseline' if i == 1 and parameters(r.raw) == self.baseline else 'Run'}   /   {r.info['input_sha256'][:9]}"
                 for i, r in enumerate(self.session.history, 1)]
        self.history.configure(values=names)
        self.history.current(self.session.history.index(run))
        self.verdict.config(text="Replay matched all 31 samples", fg=TEAL)
        self.identity.config(text=f"SHA-256    input  {run.info['input_sha256'][:16]}    /    trace  {run.info['trace_sha256'][:16]}")
        residual = run.info["max_abs_balance_residual"]
        self.balance.config(text=f"Maximum balance residual   {residual:.3g} mol")
        self.message.config(text=f"Verified   /   closed_pair/exact-f64-v1   /   {run.folder.name}", fg=TEAL)
        self.copy.config(state="normal")
        self.scale.config(state="normal")
        self.select(30)

    def submit(self):
        fields = {k: v.get() for k, v in self.fields.items()}
        self.perform(lambda: self.session.submit(fields | {"unit": "mol"}))

    def recheck(self):
        i = self.history.current()
        if i >= 0:
            saved = self.session.history[i]
            self.load(parameters(saved.raw))
            self.perform(lambda: self.session.replay(saved))

    def copy_path(self):
        if self.record:
            self.window.clipboard_clear()
            self.window.clipboard_append(str(self.record.folder))
            self.message.config(text="Copied the case folder containing input.json and the result directory.")

    def step(self, event, delta):
        if self.record and event.widget not in (*self.entries.values(), self.scale, self.history):
            self.select(max(0, min(30, self.plot.index + delta)))

    def select(self, index):
        if self.record:
            self.scale.set(index)
            self.plot.index = index
            t, a, b = self.plot.rows[index]
            for label_, value in zip(self.values, (a, b, t), strict=True):
                label_.config(text=f"{value:.8g}")
            self.plot.draw()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=DEFAULT_CLI, help="trusted local harmony executable")
    parser.add_argument("--workspace", type=Path, help="new session directory in an existing local folder")
    args = parser.parse_args()
    window = tk.Tk()
    if args.workspace is None:
        (ROOT / "runs").mkdir(exist_ok=True)
        args.workspace = ROOT / "runs" / f"workbench-{uuid4().hex[:12]}"
    try:
        session = Session(args.binary, args.workspace)
        Workbench(window, session)
    except (ValueError, OSError) as exc:
        window.destroy()
        parser.error(str(exc))
    window.mainloop()


if __name__ == "__main__":
    main()
