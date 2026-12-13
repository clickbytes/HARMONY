"""Optional local review-page check. Provide a compatible installed ChromeDriver."""

import json
from pathlib import Path
import sys
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

if not __debug__ or len(sys.argv) != 2:
    raise SystemExit("use Python without -O and supply the ChromeDriver path")
folder = Path(__file__).resolve().parents[2] / "research/evidence/G09.03"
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
    browser.get((folder.parents[1] / "benchmarks/gravity/orbits.html").as_uri())

    def el(name):
        return browser.find_element(By.ID, name)

    obj = json.loads(el("data").get_attribute("textContent"))
    assert obj["rows"] == audit["rows"]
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
        browser.refresh()
        assert browser.execute_script("return innerWidth") == width
        rows = browser.execute_script("""
           const g=id=>document.getElementById(id);
           const out=[];
           for(let c=0;c<8;c++)for(let j=0;j<5;j++)for(const frame of [0,73,128,255,256]){
             g('case').selectedIndex=c;
             g('rate').selectedIndex=j;
             g('tick').value=frame;
             g(frame%2?'case':'tick').dispatchEvent(new Event(frame%2?'change':'input'));
             const dots=[...document.querySelectorAll('circle')];
             out.push([document.documentElement.scrollWidth<=innerWidth,dots.length,
                   dots.every(p=>p.cx.baseVal.value>10&&p.cx.baseVal.value<590&&p.cy.baseVal.value>10&&p.cy.baseVal.value<410),
                   [...document.querySelectorAll('polyline')].every(p=>p.points.length===257),
                   [...document.querySelectorAll("dt b")].map(b=>b.textContent==="Pass"),
                   g("status").textContent==="Within limits",
                   ...["time","dx","dv","dt","de"].map(id=>Number(g(id).textContent))]);
           }
           return out;
        """)
        assert len(rows) == 200
        for i, (
            fits,
            count,
            bounds,
            lengths,
            passes,
            qualified,
            t,
            *values,
        ) in enumerate(rows):
            r = obj["rows"][i // 5]
            assert fits and bounds and lengths and count == (4 if r["case"] < 6 else 6)
            assert passes == r["passes"] and qualified == r["qualified"]
            assert abs(t - [0, 73, 128, 255, 256][i % 5] / 128) < 0.00051
            for value, truth in zip(
                values,
                [
                    1e8 * r["position"],
                    2000 * r["velocity"],
                    314159.2653589793 * r["period_error"],
                    r["energy"],
                ],
                strict=True,
            ):
                assert abs(value / truth - 1) < 0.00051
        assert not browser.get_log("browser")
    print(
        browser.capabilities["browserVersion"],
        "400 views, 2000 readings, 1600 gate labels",
    )
