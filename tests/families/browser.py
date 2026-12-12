"""Optional local review-page check. Provide a compatible installed ChromeDriver."""

import json
from pathlib import Path
import sys
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

if not __debug__ or len(sys.argv) != 2:
    raise SystemExit("use Python without -O and supply the ChromeDriver path")
folder = Path(__file__).resolve().parents[2] / "research/evidence/G03.04"
audit = json.loads((folder / "audit.json").read_bytes())
opts = webdriver.ChromeOptions()
for flag in [
    "--headless=new",
    "--disable-background-networking",
    "--disable-sync",
    "--disable-default-apps",
    "--no-first-run",
    "--window-size=1280,1140",
]:
    opts.add_argument(flag)
opts.set_capability("goog:loggingPrefs", {"browser": "ALL"})
with webdriver.Chrome(options=opts, service=Service(sys.argv[1])) as browser:
    browser.get((folder / "families.html").as_uri())

    def el(name):
        return browser.find_element(By.ID, name)

    obj = json.loads(el("data").get_attribute("textContent"))
    for name, rows in audit["mechanics"].items():
        assert obj["spring"][name] == [
            [
                r[k]
                for k in [
                    "steps_per_s",
                    "force_evaluations",
                    "peak_phase_rad",
                    "peak_relative_energy",
                    "bytes",
                ]
            ]
            for r in rows
        ]
    assert obj["circuit"] == [[r["input"], r["state"]] for r in audit["electrical"][:5]]

    def read(name):
        return float(el(name).text.split()[0].replace(",", ""))

    def check(name, value):
        assert abs(read(name) - value) <= abs(value) * 5.01e-6, (
            name,
            read(name),
            value,
        )

    for width in [1280, 375]:
        browser.execute_cdp_cmd(
            "Emulation.setDeviceMetricsOverride",
            dict(
                width=width,
                height=1460 if width < 400 else 1080,
                deviceScaleFactor=1,
                mobile=width < 400,
            ),
        )
        browser.execute_script("window.scrollTo(0,0)")
        assert browser.execute_script("return innerWidth") == width
        assert browser.execute_script(
            "return document.documentElement.scrollWidth === document.documentElement.clientWidth"
        )
        Select(el("spring")).select_by_value("displaced")
        Select(el("divider")).select_by_value("0")
        for name, rows in audit["mechanics"].items():
            Select(el("spring")).select_by_value(name)
            for i, row in enumerate(rows):
                browser.execute_script(
                    "const bar=document.getElementById('rate');bar.value=arguments[0];bar.dispatchEvent(new Event('input'))",
                    i,
                )
                check("phase", row["peak_phase_rad"] * 1000)
                check("energy", row["peak_relative_energy"] * 1e6)
                check("caption", row["steps_per_s"])
                check("cost", row["force_evaluations"])
                check("size", row["bytes"])
                ok = (
                    row["peak_phase_rad"] <= 2.5e-4
                    and row["peak_relative_energy"] <= 2e-5
                )
                assert el("verdict").text.startswith("Both") == ok
                assert len(browser.find_elements(By.CSS_SELECTOR, "#plot g")) == 12
                assert browser.execute_script(
                    "return Array.from(document.querySelectorAll('#plot polyline')).every(line=>Array.from(line.points).every(p=>Number.isFinite(p.x+p.y)&&p.y>=0&&p.y<=236))"
                )
        for i, row in enumerate(audit["electrical"][:5]):
            Select(el("divider")).select_by_value(str(i))
            s = row["state"]
            check("current", s["current_a"])
            check("node", s["junction_v"])
            powers = s["resistor_absorption_w"]
            for j in [0, 1]:
                check("d" + str(j + 1), s["drops_v"][j])
                check("p" + str(j + 1), powers[j])
            check("d3", -row["input"]["source_mv"] / 1000)
            check("p3", s["source_absorption_w"])
            assert abs(read("sum")) <= 2e-12
    assert not [
        item for item in browser.get_log("browser") if item["level"] == "SEVERE"
    ]
    print(
        browser.capabilities["browserVersion"],
        "24 refinements and 10 circuit views checked at desktop and mobile widths",
    )
