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
folder = Path(__file__).resolve().parents[2] / "research/evidence/G10.01"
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
    browser.get((folder / "phase.html").as_uri())

    def el(name):
        return browser.find_element(By.ID, name)

    obj = json.loads(el("data").get_attribute("textContent"))
    assert obj == audit["examples"] and len(obj) == 5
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
        for k, row in enumerate(obj):
            for i, axis in enumerate("XYZ"):
                values = browser.execute_script(
                    """
                   const g=id=>document.getElementById(id);
                   g("axis").selectedIndex=arguments[0];
                   g("rate").selectedIndex=arguments[1];
                   g("rate").dispatchEvent(new Event('input'));
                   if(document.querySelector('.line label').getBoundingClientRect().right>g('tick').getBoundingClientRect().left)throw Error('slider overlaps label');
                   const coords=['a','b'].map(id=>Array.from(g(id).points,p=>[p.x,p.y]));
                   const frames=Array.from({length:33},(_,n)=>{
                     g('tick').value=n;
                     g('tick').dispatchEvent(new Event('input'));
                     return [document.documentElement.scrollWidth<=innerWidth,
                       +g("cursor").getAttribute("x1"),g('ylabel').textContent,
                       ...['plus','minus','diff','time'].map(id=>parseFloat(g(id).textContent))];
                   });
                   return [coords,frames];
                """,
                    i,
                    k,
                )
                for n, (fits, x, label, a, b, d, t) in enumerate(values[1]):
                    assert (
                        fits
                        and x == 30 * n
                        and label == "Chance of +" + axis
                        and t == n / 16
                    )
                    expected = [row[v][n][i] for v in ("plus", "minus")]
                    for value, truth, coords in zip(
                        [a, b], expected, values[0], strict=True
                    ):
                        assert isclose(value, truth * 100, abs_tol=5.1e-5)
                        assert (
                            coords[n][0] == x
                            and abs(coords[n][1] - (1 - truth) * 192) < 1e-5
                        )
                    assert isclose(
                        d, abs(expected[0] - expected[1]) * 100, abs_tol=5.1e-5
                    )
    assert not [
        item for item in browser.get_log("browser") if item["level"] == "SEVERE"
    ]
    print(browser.capabilities["browserVersion"], "990 frames and 1980 plotted points")
