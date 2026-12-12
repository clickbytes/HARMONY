"""Optional local review-page check. Provide a compatible installed ChromeDriver."""

import json
from pathlib import Path
import sys
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait

if not __debug__ or len(sys.argv) != 2:
    raise SystemExit("use Python without -O and supply the ChromeDriver path")
folder = Path(__file__).resolve().parents[2] / "research/evidence/G03.03"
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
    browser.get((folder / "events.html").as_uri())

    def el(name):
        return browser.find_element(By.ID, name)

    obj = json.loads(el("data").get_attribute("textContent"))
    assert el("time").text == "7.5 s"
    for width in [1280, 375]:
        browser.execute_cdp_cmd(
            "Emulation.setDeviceMetricsOverride",
            dict(
                width=width,
                height=1300 if width < 400 else 1080,
                deviceScaleFactor=1,
                mobile=width < 400,
            ),
        )
        browser.execute_script("window.scrollTo(0,0)")
        assert (
            browser.execute_script("return document.documentElement.scrollWidth")
            == width
        )
        el("free").click()
        for button, case in [("free", "switch"), ("stop", "crossing")]:
            el(button).click()
            assert el(button).get_attribute("aria-pressed") == "true"
            trace = audit["cases"][case]["result"]
            assert len(browser.find_elements(By.CSS_SELECTOR, "#dots circle")) == len(
                trace["samples"]
            )
            frames = browser.execute_script("""
                const bar=document.getElementById('step');
                return Array.from({length:Number(bar.max)+1},(_,i)=>{
                    bar.value=i;bar.dispatchEvent(new Event('input'));
                    return ['time','amount'].map(k=>parseFloat(document.getElementById(k).textContent));
                })
            """)
            amounts = obj[case].copy()
            if button == "stop":
                amounts.append(trace["final"]["stock_mol"][0])
            for i, ((stamp, value), amount) in enumerate(
                zip(frames, amounts, strict=True)
            ):
                last = i == len(amounts) - 1
                expected_t = trace["final"]["seconds"] if last else i / 10
                assert (
                    abs(stamp - expected_t) <= 0.000005
                    and abs(value - amount) <= 0.0000005001
                )
        for name in ["arrival-first", "departure-first"]:
            Select(el("order")).select_by_value(name)
            final = audit["cases"][name]["result"]["final"]
            assert (
                el("outcome").text
                == f"Final occupancy {final['occupancy']} / 1 · Rejected arrivals {final['rejected']}"
            )
        for speed in [1, 2, 5]:
            Select(el("speed")).select_by_value(str(speed))
            browser.execute_script("document.getElementById('step').value=54")
            el("play").click()
            WebDriverWait(browser, 4).until(lambda _: el("play").text == "Play")
            assert (
                el("time").text == "5.49306 s" and el("amount").text == "0.500000 mol"
            )
    assert not [
        item for item in browser.get_log("browser") if item["level"] == "SEVERE"
    ]
    print(
        browser.capabilities["browserVersion"],
        "414 positions across two widths, both queue orders and all speeds verified",
    )
