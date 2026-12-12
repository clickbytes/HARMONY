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
folder = Path(__file__).resolve().parents[2] / "research/evidence/G04.03"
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
    browser.get((folder / "observation.html").as_uri())

    def el(name):
        return browser.find_element(By.ID, name)

    assert el("decision").text == "Three distinct readings"
    assert el("u-total").text == "Unresolved"
    source = json.loads(el("data").get_attribute("textContent"))
    assert source == {k: audit[k] for k in ("reviewer_traces", "covariance")}
    for width in [1280, 375]:
        browser.execute_cdp_cmd(
            "Emulation.setDeviceMetricsOverride",
            dict(
                width=width,
                height=1450 if width < 400 else 1080,
                deviceScaleFactor=1,
                mobile=width < 400,
            ),
        )
        browser.execute_script("window.scrollTo(0,0)")
        assert (
            browser.execute_script("return document.documentElement.scrollWidth")
            == width
        )
        for button in ("total", "expanded"):
            el(button).click()
            assert el(button).get_attribute("aria-pressed") == "true"
            values = browser.execute_script("""
                const slider=document.getElementById('time');
                return Array.from({length:33},(_,i)=>{
                    slider.value=i;slider.dispatchEvent(new Event('input'));
                    return ['left','mixed','right','count','next','amount','decision'].map(id=>document.getElementById(id).textContent);
                });
            """)
            for clock, record in enumerate(values):
                count = sum(
                    r["available_s"] <= clock for r in source["reviewer_traces"]["left"]
                )
                show = button == "expanded" and clock >= 7
                field = "a_umol" if show else "total_umol"
                expected = []
                for name in ("left", "mixed", "right"):
                    trace = source["reviewer_traces"][name]
                    expected.append(
                        f"{trace[count - 1][field] / 1e6:.6f} mol"
                        if count
                        else "Pending"
                    )
                expected.extend(
                    [
                        f"{count} / 7",
                        f"{2 + count * 5} s" if count < 7 else "Complete",
                        "1.000000 mol" if count else "Pending",
                        "Three distinct readings"
                        if show
                        else "One shared reading"
                        if count
                        else "No readings yet",
                    ]
                )
                assert record == expected, (clock, record, expected)
        for i, row in enumerate(source["covariance"]):
            Select(el("rho")).select_by_value(str(i))
            for key, field in [("u-a", "a_at_5s"), ("u-total", "total")]:
                val = row[field].get("standard_mol")
                assert el(key).text == (
                    "Unresolved" if val is None else f"{1000 * val:.4f} mmol"
                )
        browser.execute_script(
            "const s=document.getElementById('time');s.value=7;s.dispatchEvent(new Event('input'));window.scrollTo(0,0)"
        )
    assert not [
        item for item in browser.get_log("browser") if item["level"] == "SEVERE"
    ]
    print(
        browser.capabilities["browserVersion"],
        "desktop and mobile, 132 clock/policy states and 24 uncertainty values passed",
    )
