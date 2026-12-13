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
folder = Path(__file__).resolve().parents[3] / "research/evidence/G10.03"
audit = json.loads((folder / "evaluation/observations.json").read_bytes())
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
    browser.get((folder / "measure.html").as_uri())

    def el(name):
        return browser.find_element(By.ID, name)

    obj = json.loads(el("data").get_attribute("textContent"))
    assert obj == {k: v["scores"] for k, v in audit["modes"].items()} and len(obj) == 6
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
        for joint in range(2):
            views = browser.execute_script(
                """
                 const g=id=>document.getElementById(id);
                 g('test').selectedIndex=arguments[0];
                 return Array.from({length:65},(_,n)=>{
                     g('mode').selectedIndex=n%6;
                     g('case').selectedIndex=n;
                     g('case').dispatchEvent(new Event('change'));
                     return [document.documentElement.scrollWidth<=innerWidth,
                         g('status').textContent,
                         [...g('rows').rows].map(tr=>[
                              tr.className,
                              ...[...tr.querySelectorAll('span')].map(e=>[+e.textContent,e.className]),
                              parseInt(tr.querySelector('b').textContent),
                              parseFloat(tr.querySelector('i').style.width)])
                     ];
                 });
                 """,
                joint,
            )
            assert len(views) == 65
            for n, (fits, status, cells) in enumerate(views):
                assert fits and len(cells) == 6
                for i, (values, (focus, energy, radius, count, bar)) in enumerate(
                    zip(obj.values(), cells, strict=True)
                ):
                    row = values[n]
                    assert (focus == "focus") == (i == n % 6)
                    key = "joint_ok" if joint else "levels_ok"
                    if i == n % 6:
                        assert ("Pass" in status) == row[key] and status.endswith(
                            "case " + str(n)
                        )
                    assert count == sum(x[key] for x in values)
                    assert isclose(bar, 100 * count / 65, rel_tol=5.1e-6)
                    for k, (x, c) in zip(
                        ["energy", "radius"], [energy, radius], strict=True
                    ):
                        assert isclose(x, row[k], rel_tol=0.0051) and (c == "fail") == (
                            row[k] > 1e-8
                        )
    assert not [
        item for item in browser.get_log("browser") if item["level"] == "SEVERE"
    ]
    print(
        browser.capabilities["browserVersion"],
        "260 views, 1560 route counts and 3120 errors",
    )
