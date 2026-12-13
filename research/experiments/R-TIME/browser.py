"""Optional local review-page check. Provide a compatible installed ChromeDriver."""

import json
from pathlib import Path
import sys
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

if not __debug__ or len(sys.argv) != 2:
    raise SystemExit("use Python without -O and supply the ChromeDriver path")
folder = Path(__file__).resolve().parents[3] / "research/evidence/G10.05"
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
    browser.get((folder / "clocks.html").as_uri())

    def el(name):
        return browser.find_element(By.ID, name)

    obj = json.loads(el("data").get_attribute("textContent"))
    assert obj == audit["panels"] and len(obj) == 84
    for width in [1280, 375]:
        browser.execute_cdp_cmd(
            "Emulation.setDeviceMetricsOverride",
            dict(
                width=width,
                height=1450 if width < 400 else 1020,
                deviceScaleFactor=1,
                mobile=width < 400,
            ),
        )
        browser.refresh()
        assert browser.execute_script("return innerWidth") == width
        result = browser.execute_script("""
           const g=id=>document.getElementById(id);
           const output=[];
           for(let p=0;p<84;p++) {
             g('lambda').selectedIndex=Math.floor(p/28);
             g('mask').selectedIndex=Math.floor(p/4)%7;
             g('axis').selectedIndex=p%4;
             for(let e=0;e<5;e++) {
               g('eps').selectedIndex=e;
               g('tick').value=[0,12,52,89,90][e];
               g(e%2?'tick':'eps').dispatchEvent(new Event(e%2?'input':'change'));
               const curve=g('plot').querySelector('polyline');
               const point=curve.points.getItem(+g('tick').value);
               const mark=g('plot').querySelector('circle');
               output.push([document.documentElement.scrollWidth<=innerWidth,
                   curve.points.length,Math.abs(point.x-mark.cx.baseVal.value)+Math.abs(point.y-mark.cy.baseVal.value),
                   ...['time','distance','rate','first','count','verdict'].map(id=>g(id).textContent)]);
             }
           }
           return output;
        """)
        assert len(result) == 420
        for n, (fits, size, miss, time, d, r, f, c, v) in enumerate(result):
            p, e = divmod(n, 5)
            row = obj[p]
            tick = [0, 12, 52, 89, 90][e]
            assert fits and size == 91 and miss < 0.001
            assert (
                float(time) == tick / 100
                and abs(float(d) - row["distances"][tick]) < 5.01e-8
            )
            if tick == 0 or row["key"][2] == 4:
                assert r == "Any"
            else:
                assert abs(float(r) - row["rates"][tick]) < 5.01e-7
            first = row["first"][e]
            assert f == ("None" if first is None else f"{first / 100:.2f}")
            assert c == f"{row['counts'][e]} / 91"
            assert v == (
                "Separated"
                if row["distances"][tick]
                > 2 * [0, 0.0001, 0.001, 0.005, 0.01][e] + 2e-12
                else "Unresolved"
            )
        assert not browser.get_log("browser")
    print(
        browser.capabilities["browserVersion"], "840 views, 5040 readouts, 840 markers"
    )
