"""Exercise real Tk widgets in a hidden window on a machine with a desktop."""
from dataclasses import replace
import json
from pathlib import Path
import shutil
import sys
import tempfile
import tkinter as tk

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import offline, snapshot
from session import Session
from desktop import Workbench


def test(window, binary, work):
    errors = []
    window.report_callback_exception = lambda *exc: errors.append(str(exc[1]))
    session = Session(binary, work / "desktop")
    app = Workbench(window, session)
    window.update()
    baseline, = session.history
    assert app.record == baseline and app.history.current() == 0
    original = snapshot(baseline.folder)
    # Check layout at both the minimum and default sizes. Do not capture the user's desktop.
    heights = []
    for size in ("975x660", "1130x730"):
        window.geometry(size)
        window.update()
        assert app.plot.winfo_width() >= 460 and app.plot.winfo_height() >= 130
        heights.append(app.plot.winfo_height())
        for widget in [app.run_button, app.copy, app.history, app.balance, app.identity, *app.entries.values()]:
            assert widget.winfo_x() >= 0 and widget.winfo_y() >= 0
            assert widget.winfo_width() >= widget.winfo_reqwidth(), (widget, widget.winfo_width())
            assert widget.winfo_height() >= widget.winfo_reqheight()
    entry = app.entries["a_to_b"]

    def edit(value):
        entry.delete(0, "end")
        entry.insert(0, value)
        window.update()
        assert app.record is None and not app.plot.rows and app.verdict["text"] == "Draft"
        assert not app.plot.find_withtag("samples1") and app.copy["state"] == "disabled"
        app.run_button.invoke()
        window.update()

    edit("0.20")
    edited = session.history[1]
    assert app.record == edited and edited.raw == baseline.raw.replace(b"0.15", b"0.20")
    assert app.history.current() == 1 and len(app.plot.rows) == 31
    for series in (1, 2):
        assert len(app.plot.find_withtag(f"samples{series}")) == 31
    for i in (0, 1, 15, 30):
        app.scale.set(i)
        window.update()
        t, a, b = edited.rows[i]
        assert [v["text"] for v in app.values] == [f"{v:.8g}" for v in (a, b, t)]
    app.plot.event_generate("<Button-1>", x=87, y=18)
    window.update()
    assert app.plot.index == 0
    app.reset_button.invoke()
    window.update()
    assert entry.get() == "0.15" and app.record is None and not app.plot.rows
    edit("1e-400")
    assert "refused" in app.verdict["text"] and not app.plot.rows and app.record is None
    assert len(session.history) == 2

    # Present a damaged copy in place of the edited entry. Keep both genuine records intact.
    clean = snapshot(edited.folder)
    copy = work / "broken"
    shutil.copytree(edited.folder, copy)
    (copy / "result/trace.csv").write_bytes(b"damaged\n")
    session.history[1] = replace(edited, folder=copy)
    app.check_button.invoke()
    window.update()
    assert "refused" in app.verdict["text"] and app.record is None and not app.plot.rows
    assert all(v["text"] == "—" for v in app.values)
    app.history.current(0)
    app.history.event_generate("<<ComboboxSelected>>")
    window.update()
    assert app.record == baseline and app.entries["a_to_b"].get() == "0.15"
    assert "matched" in app.verdict["text"] and app.plot.rows == baseline.rows
    assert original == snapshot(baseline.folder) and clean == snapshot(edited.folder)
    assert not errors, errors
    return dict(tk=window.tk.call("info", "patchlevel"), sizes=["975x660", "1130x730"],
                plot_heights=heights, samples_per_series=31, valid_edit=True, invalid_draft_refused=True,
                tampered_replay_withheld=True, baseline_recovered=True, callbacks_failed=len(errors))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Supply the local harmony executable using unoptimized Python.")
    sys.addaudithook(offline)
    with tempfile.TemporaryDirectory() as work:
        root = tk.Tk()
        root.attributes("-alpha", 0)
        root.geometry("+10000+10000")
        try:
            print(json.dumps(test(root, Path(sys.argv[1]).resolve(strict=True), Path(work)), indent=2))
        finally:
            root.destroy()
