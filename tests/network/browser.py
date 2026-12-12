"""Optional local smoke test. Use an installed Selenium 4 and compatible driver."""

import json
from pathlib import Path
import sys
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

root = Path.cwd() / "research/evidence/G03.02"
opts = webdriver.ChromeOptions()
for flag in [
    "--headless=new",
    "--disable-background-networking",
    "--disable-sync",
    "--disable-default-apps",
    "--no-first-run",
    "--window-size=1360,1120",
]:
    opts.add_argument(flag)
opts.set_capability("goog:loggingPrefs", {"browser": "ALL"})
driver_path = sys.argv[1]  # Provide a compatible local ChromeDriver executable.
with webdriver.Chrome(options=opts, service=Service(driver_path)) as browser:
    print(browser.capabilities["browserVersion"])
    browser.get((root / "network.html").resolve().as_uri())

    def el(name):
        return browser.find_element(By.ID, name)

    assert el("a").text == "0.370974"
    assert el("total").text == "1.750 mol"
    audit = json.loads((root / "comparison.json").read_bytes())
    for case in ["pair", "ramp"]:
        el(case).click()
        for idx, run in enumerate(audit["cases"][case]["runs"]):
            browser.find_elements(By.CSS_SELECTOR, "#steps button")[idx].click()
            assert el("count").text == str(run["evaluations"])
            assert el("decision").text == (
                "Within target"
                if run["max_error_mol"]["matrix_stock"] <= 5e-10
                else "Above target"
            )
            rows = browser.execute_script("""
                const slider=document.getElementById("time");
                return Array.from({length:31},(_,i)=>{
                    slider.value=i;slider.dispatchEvent(new Event('input'));
                    return ["a","b","c","ab","bc","inflow","total","rate"].map(k=>+document.getElementById(k).textContent.split(" ")[0]);
                })
            """)
            for t, (expected, values) in enumerate(
                zip(run["points"], rows, strict=True)
            ):
                target = expected + [
                    sum(expected[:3]),
                    0.01 + 0.001 * t if case == "ramp" else 0,
                ]
                for n, (x, y) in enumerate(zip(target, values, strict=True)):
                    assert abs(x - y) <= 0.50001 * 10 ** (
                        -[6, 6, 6, 4, 4, 3, 3, 3][n]
                    ), (case, idx, t, n, x, y)
    print("372 states, 2976 readouts, 12 resolution choices verified")
    el("play").click()
    WebDriverWait(browser, 4).until(lambda _: el("clock").text in ["1 s", "2 s"])
    el("play").click()
    before = el("clock").text
    time.sleep(0.65)
    assert before == el("clock").text
    el("chart").click()
    assert el("clock").text in ("13 s", "14 s", "15 s")
    el("time").send_keys(Keys.END)
    browser.execute_cdp_cmd(
        "Emulation.setDeviceMetricsOverride",
        dict(width=375, height=1400, deviceScaleFactor=1, mobile=True),
    )
    browser.execute_script("window.scrollTo(0,0)")
    assert browser.execute_script("return document.documentElement.scrollWidth") == 375
    logs = browser.get_log("browser")
    print("no overflow, browser logs", logs)
    assert not [x for x in logs if x["level"] == "SEVERE"]
