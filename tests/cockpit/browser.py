"""Exercise the local page in Chrome with a supplied driver, never a download."""
from math import isclose
import json
from pathlib import Path
import sys
import tempfile
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit  # noqa: E402

ROOT, APP = audit.ROOT, audit.APP


def check(driver, page, data):
    driver.get(page.as_uri())
    js = driver.execute_script

    def el(name):
        return driver.find_element(By.ID, name)

    def visit(name):
        button = driver.find_element(By.CSS_SELECTOR, f'nav [data-page="{name}"]')
        button.send_keys(Keys.ENTER)
        assert button.get_attribute("aria-current") == "page"
        assert js("return document.activeElement.id") == "heading"
        fit()

    def fit():
        assert js("return document.documentElement.scrollWidth <= innerWidth"), js("return innerWidth")

    def links():
        for path in js("return Array.from(document.links, x=>x.getAttribute('href'))"):
            assert ":" not in path and "\\" not in path
            dest = (ROOT/APP/path).resolve(strict=True)
            assert dest.is_relative_to(ROOT) and dest.is_file(), path
            targets.add(path)

    targets = set()
    assert json.loads(el("snapshot").get_attribute("textContent")) == data
    assert not el("alert").is_displayed()
    for width in (1280, 320):
        driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride",
                               dict(width=width, height=950, deviceScaleFactor=1, mobile=width < 400))
        driver.refresh()
        assert js("return innerWidth") == width
        visit("home")
        for r in data["cost"]:
            assert f'{r["median_ns"]/1e6:.4f} ms' in el("screen").text
        for key, run in data["runs"]["cases"].items():
            driver.find_element(By.CSS_SELECTOR, f'[data-run="{key}"]').send_keys(Keys.ENTER)
            slider = el("clock")
            slider.send_keys(Keys.HOME)
            slider.send_keys(Keys.ARROW_RIGHT)
            assert el("time").text == "1 s"
            links()
            probes = js("""
                const clock=document.getElementById("clock");
                return Array.from({length:31},(_,i)=>{
                    clock.value=i;
                    clock.dispatchEvent(new Event('input',{bubbles:true}));
                    const chart=document.getElementById('chart');
                    return [document.getElementById("time").textContent,
                      Array.from(document.querySelectorAll('td'),x=>x.textContent),
                      Array.from(chart.querySelectorAll("circle[r='5.5']"),x=>[x.cx.baseVal.value,x.cy.baseVal.value]),
                      chart.clientWidth,chart.clientHeight,
                      document.documentElement.scrollWidth<=innerWidth];
                });
            """)
            for frame, (clock, cells, points, w, h, fits) in zip(run["frames"], probes, strict=True):
                assert clock == str(frame["t"])+" s" and fits
                assert len(cells) == 6 and len(points) == 2
                for cell, value in zip(cells[:4], frame["actual"]+frame["expected"], strict=True):
                    assert abs(float(cell)-float(value)) <= 5.0001e-7
                for cell, value in zip(cells[4:], frame["errors"], strict=True):
                    assert isclose(float(cell), float(value), rel_tol=5.001e-4)
                for (x, y), stock in zip(points, frame["actual"], strict=True):
                    assert abs(x-(31+(w-45)*frame["t"]/30)) < 0.0001
                    limit = 1 if key == "exchange" else 20
                    assert abs(y-(h-25-(h-35)*float(stock)/limit)) < 0.0001
            assert run["unit"] in el("readings").text and run["threshold"] in el("readings").text
        visit("studies")
        assert [x.get_dom_attribute("href") for x in driver.find_elements(By.CLASS_NAME, "tile")] == [
            "../../"+s["path"] for s in data["studies"]]
        links()
        visit("library")
        body = el("screen").get_attribute("textContent")
        for entry in data["library"]["entries"]:
            assert entry["description"] in body and entry["limit"] in body
            assert entry.get("revision", entry.get("base_revision")) in body
        for pin in data["library"]["local_artifacts"]:
            assert pin["sha256_lf"] in body
        links()
        visit("gaps")
        for row in data["gaps"]:
            assert row["question"] in el("screen").text and row["next"] in el("screen").text
        links()
        visit("roadmap")
        links()
        view = data["roadmap"]
        rows = js("""
            return Array.from(document.querySelectorAll('.task'),d=>{
             d.open=true;
             return [d.id,d.querySelector("summary").textContent,
                     Array.from(d.querySelectorAll('[data-task]'),x=>x.dataset.task),d.textContent];
            });
        """)
        fit()
        for (dom, heading, edges, text), task in zip(rows, view["tasks"], strict=True):
            assert dom == "task-"+task["id"] and task["title"] in heading
            assert task["acceptance"] in text and task["action"] in text
            assert edges == task["depends_on"] + [t["id"] for t in view["tasks"] if task["id"] in t["depends_on"]]
        driver.find_element(By.ID, "query").send_keys("G06.05")
        assert "task-G06.05" in [n.get_attribute("id") for n in driver.find_elements(By.CLASS_NAME, "task")]
        js("document.querySelector('[data-task=\"G06.03\"]').click()")
        assert el("task-G06.03").get_attribute("open")
        for value, expected in view["totals"].items():
            js("document.querySelector('[data-scope=\"'+arguments[0]+'\"]').click()", value)
            assert len(driver.find_elements(By.CLASS_NAME, "task")) == expected
        el("reset").send_keys(Keys.ENTER)
        js("let s=document.getElementById('status');s.value='ready';s.dispatchEvent(new Event('input',{bubbles:true}))")
        assert len(driver.find_elements(By.CLASS_NAME, "task")) == sum(
            t["ready"] and not t["external_authorization_required"] for t in view["tasks"])
        visit("impact")
        links()
        for key, case in data["impact"].items():
            js("let s=document.getElementById('scenario');s.value=arguments[0];s.dispatchEvent(new Event('input',{bubbles:true}))", key)
            assert js("return Array.from(document.querySelectorAll('ol li .mono'),n=>n.textContent)") == [
                t["target"] for t in case["pending"]]
            for t in case["pending"]:
                assert all(p in el("incident").text for p in t["causes"])
            assert ("Conclusion retained" in el("incident").text) == bool(case["retained"])
            fit()
    return len(targets)


def main():
    if not __debug__ or len(sys.argv) not in (2, 3) or (len(sys.argv) == 3 and sys.argv[2] != "--published"):
        raise SystemExit("use Python without -O and supply ChromeDriver, optionally --published")
    driver = Path(sys.argv[1]).resolve(strict=True)
    data, outputs = audit.original()
    opts = webdriver.ChromeOptions()
    for flag in ["--headless=new", "--disable-background-networking", "--disable-sync",
                 "--disable-default-apps", "--no-first-run", "--window-size=1280,1140"]:
        opts.add_argument(flag)
    opts.set_capability("goog:loggingPrefs", {"browser": "ALL", "performance": "ALL"})
    with tempfile.TemporaryDirectory(prefix="Harmony display ") as directory, \
            webdriver.Chrome(options=opts, service=Service(str(driver))) as chrome:
        scratch = Path(directory)
        if len(sys.argv) == 3:
            page = ROOT/APP/"index.html"
            assert page.read_bytes().replace(b"\r\n", b"\n") == outputs["--html"]
        else:
            page = scratch/"preview.html"
            page.write_bytes(outputs["--html"])
        links = check(chrome, page, data)
        audit.scratch_tree(scratch)
        (scratch/"research/runs/thermal/trace.csv").unlink()
        state = audit.read(audit.STATE)
        state["tasks"]["</script><img src=x>"] = state["tasks"]["G00.01"]
        (scratch/audit.STATE).write_text(json.dumps(state), encoding="utf-8")
        damaged = scratch/"failure.html"
        damaged.write_bytes(audit.invoke(scratch, "--html", 2))
        chrome.get(damaged.as_uri())
        alert = chrome.find_element(By.ID, "alert")
        assert alert.is_displayed() and "Runs" in alert.text and "Roadmap" in alert.text
        assert not chrome.find_elements(By.CSS_SELECTOR, "img, .metric, #chart")
        logs = [json.loads(e["message"])["message"] for e in chrome.get_log("performance")]
        requests = [r["params"]["request"]["url"] for r in logs if r["method"] == "Network.requestWillBeSent"]
        assert requests and all(u.startswith("file:") for u in requests), requests
        assert not [e for e in chrome.get_log("browser") if e["level"] == "SEVERE"]
        print(chrome.capabilities["browserVersion"], "124 views, 744 table values, 248 points,",
              links, "distinct local targets,", len(requests), "file requests, no network")


if __name__ == "__main__":
    main()
