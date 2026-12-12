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
folder = Path(__file__).resolve().parents[2] / "research/evidence/G02.06"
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
    browser.get((folder / "premises.html").as_uri())

    def el(name):
        return browser.find_element(By.ID, name)

    obj = json.loads(el("data").get_attribute("textContent"))
    assert obj["outcome"] == [row["exit"] for row in audit["premise_controls"]]
    assert obj["cases"] == [row["actual"] for row in audit["comparisons"]]
    assert el("time").text == "2 ms"
    for width in [1280, 375]:
        browser.execute_cdp_cmd(
            "Emulation.setDeviceMetricsOverride",
            dict(
                width=width,
                height=2180 if width < 400 else 1410,
                deviceScaleFactor=1,
                mobile=width < 400,
            ),
        )
        browser.execute_script("window.scrollTo(0,0)")
        assert browser.execute_script("return innerWidth") == width
        assert browser.execute_script(
            "return document.documentElement.scrollWidth===document.documentElement.clientWidth"
        )
        rows = browser.execute_script("""
            const boxes=Array.from(document.querySelectorAll('#facts input'));
            return Array.from({length:32},(_,mask)=>{
              boxes.forEach((box,i)=>box.checked=Boolean(mask & (1<<i)));
              boxes[0].dispatchEvent(new Event('change'));
              return ['count','answer','time'].map(name=>document.getElementById(name).textContent);
            });
        """)
        for (count, answer, elapsed), row in zip(
            rows, audit["premise_controls"], strict=True
        ):
            assert count == f"{len(row['given'])} of 5 supplied"
            assert (elapsed == "Withheld") == bool(row["exit"])
            assert (answer == "Premises incomplete") == bool(row["exit"])
        browser.find_elements(By.CSS_SELECTOR, "#facts input")[1].click()
        assert el("time").text == "Withheld"
        el("reset").click()
        assert el("count").text.lower() == "5 of 5 supplied"
        for i, row in enumerate(obj["cases"]):
            if "seconds" in row:
                Select(el("diffusion")).select_by_value(str(i))
                assert el("time").text == f"{row['seconds'] * 1000:.0f} ms"
                assert el("length").text == f"{row['ports']['rms_m'] * 1e6:.0f} µm"
                assert el("diff").text == f"{row['ports']['d_m2_s'] * 1e12:.0f} µm²/s"
            else:
                Select(el("spring")).select_by_value(str(i))
                assert el("steps").text == str(row["step"])
                assert el("position").text == f"{row['x_m'] * 1e3:.5f} mm"
                assert el("velocity").text == f"{row['v_m_per_s'] * 1e3:.5f} mm/s"
        Select(el("diffusion")).select_by_value("0")
        Select(el("spring")).select_by_value("4")
    assert not [
        item for item in browser.get_log("browser") if item["level"] == "SEVERE"
    ]
    print(
        browser.capabilities["browserVersion"],
        "64 premise selections, 8 diffusion readouts, 14 spring endpoints and two resets verified",
    )
