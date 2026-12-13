"""Browser regression for a local all-edition. Supply a local ChromeDriver, no auto-install."""

import argparse
import json
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait


def run(bundle, driver):
    options = webdriver.ChromeOptions()
    for arg in (
        "--headless=new",
        "--disable-background-networking",
        "--disable-sync",
        "--no-first-run",
        "--no-proxy-server",
    ):
        options.add_argument(arg)
    options.set_capability(
        "goog:loggingPrefs", {"performance": "ALL", "browser": "ALL"}
    )
    with webdriver.Chrome(service=Service(str(driver)), options=options) as browser:
        browser.execute_cdp_cmd("Network.enable", {})
        browser.execute_cdp_cmd(
            "Network.setBlockedURLs", {"urls": ["http://*", "https://*"]}
        )
        js = browser.execute_script

        def visit(name):
            js("history.replaceState(null,'','#'+arguments[0]);render()", name)
            assert js("return document.documentElement.scrollWidth <= innerWidth"), name

        for width in (1390, 390, 320):
            browser.execute_cdp_cmd(
                "Emulation.setDeviceMetricsOverride",
                dict(width=width, height=950, deviceScaleFactor=1, mobile=width < 500),
            )
            browser.get((bundle / "index.html").as_uri())
            assert js(
                "return Array.from(document.querySelectorAll('main ol'),e=>e.start)"
            ) == list(range(1, 24, 3))
            visit("home")
            assert js("return document.querySelectorAll('.chart i').length") == 65
            browser.find_element(By.ID, "radius").send_keys(Keys.SPACE)
            assert js("return document.querySelectorAll('.chart i.miss').length") == 32
            assert "Case 1 " in browser.find_element(By.ID, "detail").text
            browser.find_element(By.ID, "case").send_keys(Keys.ARROW_DOWN)
            assert "Case 2 " in browser.find_element(By.ID, "detail").text
            visit("diffusion")
            assert js("""return [...Array(32).keys()].every(i=>{
              Array.from(document.querySelectorAll('fieldset input')).forEach((el,j)=>el.checked=!!(i&(1<<j)));
              document.querySelector('fieldset input').dispatchEvent(new Event('change'));
              return document.querySelector('#decision').textContent.includes(i===31?'Complete':'withheld');
            })""")
            browser.find_element(By.ID, "units").send_keys(Keys.ARROW_DOWN)
            assert "1000000000 nm" in browser.find_element(By.ID, "controls").text
            browser.find_element(By.ID, "search").send_keys("Rydberg")
            assert js("return document.querySelectorAll('.row').length") > 0
            for name in (
                "sources",
                "views",
                "tasks",
                "docs/ITERATIONS.md|g0206",
                "docs/developer.md",
                "docs/lineage.md",
                "library",
                "research/reviews/G10.03.md",
            ):
                visit(name)
            visit("tasks|G10.03")
            assert js("return document.getElementById('G10.03').open")
            visit("docs/HANDBOOK_BUILD.md")
            WebDriverWait(browser, 5).until(
                lambda dr: js(
                    "return document.querySelector('img.flow')?.naturalWidth>0"
                )
            )
            js("document.querySelector('img.flow').click()")
            assert js("return !!document.querySelector('dialog[open]')")
            js("document.querySelector('dialog').close()")
            if width == 320:
                fails = js(
                    """const o=[];for(const p of Object.keys(D.pages)){main.innerHTML="";doc(p);if(document.documentElement.scrollWidth>innerWidth||!main.querySelector("h1"))o.push(p)}return o"""
                )
                assert not fails, fails
        count = js("return Object.keys(D.pages).length")
        exhibits = list((bundle / "views").glob("*.html"))
        assert len(exhibits) == js("return Object.keys(D.demos).length")
        for exhibit in exhibits:
            browser.get(exhibit.as_uri())
            assert js("return document.body.innerText.trim().length") > 20, exhibit
        logs = [
            json.loads(e["message"])["message"] for e in browser.get_log("performance")
        ]
        paths = [
            r["params"]["request"]["url"]
            for r in logs
            if r["method"] == "Network.requestWillBeSent"
        ]
        unexpected = [s for s in paths if not s.startswith(("file:", "data:"))]
        assert not unexpected, unexpected
        errors = [e for e in browser.get_log("browser") if e["level"] == "SEVERE"]
        assert not errors, errors[:3]
        print(
            count,
            "pages,",
            len(exhibits),
            "exhibits,",
            len(paths),
            "local requests, no browser errors",
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("driver", type=Path)
    args = parser.parse_args()
    run(args.bundle.resolve(), args.driver.resolve())
