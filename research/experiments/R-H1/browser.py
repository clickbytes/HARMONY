"""Optional local review-page check. Provide a compatible installed ChromeDriver."""

import json
from pathlib import Path
import sys
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

if not __debug__ or len(sys.argv) != 2:
    raise SystemExit("use Python without -O and supply the ChromeDriver path")
folder = Path(__file__).resolve().parents[3] / "research/evidence/G03.06"
audit = json.loads((folder / "comparison.json").read_bytes())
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
    browser.get((folder / "pilot.html").as_uri())

    def el(name):
        return browser.find_element(By.ID, name)

    obj = json.loads(el("data").get_attribute("textContent"))
    assert obj == audit["cases"]
    for width in [1280, 375]:
        browser.execute_cdp_cmd(
            "Emulation.setDeviceMetricsOverride",
            dict(
                width=width,
                height=1450 if width < 400 else 950,
                deviceScaleFactor=1,
                mobile=width < 400,
            ),
        )
        browser.refresh()
        assert browser.execute_script("return innerWidth") == width
        # OPTIONAL_CAPTURE
        rows = browser.execute_script("""
            function pick(id, value){
              const e=document.getElementById(id);
              e.value=value;
              e.dispatchEvent(new Event('change'));
            }
            const result=[];
            for(const row of document.getElementById('case').options){
              pick('case',row.value);
              for(const level of document.getElementById('level').options){
                pick('level',level.value);
                for(const ref of ['oracle','direct']){
                  pick('reference',ref);
                  const text=id=>document.getElementById(id).textContent;
                  const values=id=>Array.from(document.querySelectorAll('#'+id+' tr'),tr=>Array.from(tr.cells,c=>c.textContent));
                  result.push([row.value,Number(level.value),ref,values('errors'),values('actions'),
                    Number(text('work')),Number(text('samples')),text('detail'),
                    document.documentElement.scrollWidth===document.documentElement.clientWidth]);
                }
              }
            }
            return result;
        """)
        expected = {
            (name, item["level"], ref)
            for name, case in obj.items()
            for item in case["levels"]
            for ref in ("direct", "oracle")
        }
        assert len(rows) == len(expected) == 46
        for name, level, ref, errors, actions, work, samples, detail, fits in rows:
            expected.remove((name, level, ref))
            assert fits, (name, level, ref, width)
            item = next(x for x in obj[name]["levels"] if x["level"] == level)
            assert samples == item["work"]["projections"]
            assert work == sum(item["work"].values()) - samples
            assert (detail == "Primary comparison") == (level == 2)
            assert len(errors) == len(item["peak_errors"][ref])
            for key, err, unit, at in errors:
                p = item["peak_errors"][ref][key]
                assert p["unit"] == unit and p["at_s"] == float(at)
                assert float(format(p["error"], ".3e")) == float(err)
            assert actions == [
                [
                    str(x["event"]["tick"]),
                    str(x["event"]["priority"]),
                    "Arrival" if x["event"]["code"] == 1 else "Departure",
                    str(x["after"][0]),
                    str(x["after"][2]),
                ]
                for x in item["changes"]
            ]
        assert not expected
    assert not [
        item for item in browser.get_log("browser") if item["level"] == "SEVERE"
    ]
    print(
        browser.capabilities["browserVersion"],
        "92 case, resolution, comparator and viewport combinations verified",
    )
