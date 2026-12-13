"""Optional local review-page check. Provide a compatible installed ChromeDriver."""

import json
from math import isclose
from pathlib import Path
import sys
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

if not __debug__ or len(sys.argv) != 2:
    raise SystemExit("use Python without -O and supply the ChromeDriver path")
folder = Path(__file__).resolve().parents[3] / "research/evidence/G10.04"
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
    browser.get((folder / "mass.html").as_uri())

    def el(name):
        return browser.find_element(By.ID, name)

    obj = json.loads(el("data").get_attribute("textContent"))
    assert obj == audit["results"] and len(obj) == 16
    for width in [1280, 375]:
        browser.execute_cdp_cmd(
            "Emulation.setDeviceMetricsOverride",
            dict(
                width=width,
                height=1450 if width < 400 else 960,
                deviceScaleFactor=1,
                mobile=width < 400,
            ),
        )
        browser.refresh()
        assert browser.execute_script("return innerWidth") == width
        # OPTIONAL_CAPTURE
        for i, row in enumerate(obj):
            probes = browser.execute_script(
                """
                const g=id=>document.getElementById(id);
                g('pole').selectedIndex=Math.floor(arguments[0]/4);
                g('az').selectedIndex=arguments[0]%4;
                g('az').dispatchEvent(new Event('change'));
                return [document.documentElement.scrollWidth<=innerWidth,
                     +g('pole').value,+g('az').value,
                     [...document.querySelectorAll('.track b')].map(e=>[parseFloat(e.style.width),parseFloat(e.style.left)]),
                     [...document.querySelectorAll('output')].map(e=>parseFloat(e.textContent)),
                     [...document.querySelectorAll('.grid strong')].map(e=>parseFloat(e.textContent)),
                     g('external').textContent];
            """,
                i,
            )
            fits, M, a, bars, numbers, masses, ext = probes
            assert fits and M == row["pole"] and a == row["az"]
            for key, bar, shown in zip(
                ["matching", "coefficient", "net"], bars, numbers, strict=True
            ):
                value = row["shifts_mev"][key]
                assert isclose(bar[0], abs(value) * 100 / 6, rel_tol=5.1e-6)
                assert isclose(bar[1], 50 + min(value, 0) * 100 / 6, rel_tol=5.1e-6)
                assert isclose(shown, value, abs_tol=5.1e-5)
            for key, shown in zip(
                ["continuity", "matched", "updated"], masses, strict=True
            ):
                assert isclose(row["mass_gev"][key], shown, abs_tol=5.1e-7)
            assert (
                f"{row['full_gev']:.6f} GeV" in ext
                and row["printed_minus_full_mev"] > 0
            )
            assert f"{row['printed_minus_full_mev']:.4f} MeV" in ext
    assert not [
        item for item in browser.get_log("browser") if item["level"] == "SEVERE"
    ]
    print(browser.capabilities["browserVersion"], "32 views, 96 bars, 256 readouts")
