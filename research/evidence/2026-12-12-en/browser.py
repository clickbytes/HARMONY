"""Optional local smoke test. Use an installed Selenium 4 and compatible driver."""
import csv
from pathlib import Path
import sys
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

root = Path.cwd() / "research/runs"
opts = webdriver.ChromeOptions()
for flag in ["--headless=new", "--disable-background-networking", "--disable-sync",
             "--disable-default-apps", "--no-first-run", "--window-size=1360,1120"]:
    opts.add_argument(flag)
opts.set_capability('goog:loggingPrefs', {'browser': 'ALL'})
driver_path = sys.argv[1]  # Provide a compatible local ChromeDriver executable.
with webdriver.Chrome(options=opts, service=Service(driver_path)) as browser:
    print(browser.capabilities["browserVersion"])
    browser.get((root / "report.html").as_uri())
    def el(name):
        return browser.find_element(By.ID, name)
    assert browser.find_element(By.TAG_NAME, "html").get_attribute("lang") == "en"
    assert el("play").text.endswith("Play")
    snapshots = browser.execute_script("""
        const slider=document.getElementById("time");
        return Array.from({length:31},(_,i)=>{
            slider.value=i;slider.dispatchEvent(new Event('input'));
            return ["a","b","hot","cold","sum","energy"].map(id=>document.getElementById(id).textContent);
        })
    """)
    def trace(name):
        with (root/name/"trace.csv").open(newline="") as src:
            return [(float(a),float(b)) for _,a,b in list(csv.reader(src))[1:]]
    assert len(snapshots)==len(trace("exchange"))==len(trace("thermal"))==31
    for i,((a,b),(u,v)) in enumerate(zip(trace("exchange"),trace("thermal"))):
        values = [a,b,300+u/2,300+v/6,a+b,u+v]
        units = ["mol","mol","K","K","mol","J"]
        assert snapshots[i]==[f"{x:.6f} {unit}" for x,unit in zip(values,units)], i
    print("186 readouts checked")
    browser.refresh()
    assert el("a").text == "0.525910 mol"
    el("time").send_keys(Keys.HOME)
    assert el("hot").text == "310.000000 K"
    assert el("cold").text == "300.000000 K"
    el("time").send_keys(Keys.END)
    assert el("hot").text == "302.518591 K"
    assert el("cold").text == "302.493803 K"
    el("play").click()
    assert el("play").text.endswith("Pause")
    WebDriverWait(browser,4).until(lambda _: el('clock').text in ('1 s','2 s'))
    el("play").click()
    before = el("clock").text
    time.sleep(.65)
    assert el("clock").text == before
    el("heat").click()
    print("plot click", el("clock").text)
    assert el("clock").text in ("13 s","14 s","15 s")
    browser.find_element(By.TAG_NAME, "summary").click()
    assert browser.find_element(By.CSS_SELECTOR, "details p").is_displayed()
    browser.execute_cdp_cmd("Emulation.setDeviceMetricsOverride",dict(width=375,height=962,deviceScaleFactor=1,mobile=True))
    browser.execute_script("window.scrollTo(0,0)")
    assert browser.execute_script("return document.documentElement.scrollWidth") == 375
    print("mobile",el("a").text,el("energy").text)
    logs=browser.get_log("browser")
    print(logs)
    assert not [x for x in logs if x["level"]=="SEVERE"]
