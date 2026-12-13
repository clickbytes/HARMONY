"""Optional local review-page check. Provide a compatible installed ChromeDriver."""
import json
from math import isclose
from pathlib import Path
import sys
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

if not __debug__ or len(sys.argv)!=2:
    raise SystemExit("use Python without -O and supply the ChromeDriver path")
folder=Path(__file__).resolve().parents[3]/"research/evidence/G07.03"
audit=json.loads((folder/"assessment.json").read_bytes())
opts=webdriver.ChromeOptions()
for flag in ["--headless=new","--disable-background-networking","--disable-sync","--disable-default-apps","--no-first-run","--window-size=1280,1140"]:
    opts.add_argument(flag)
opts.set_capability("goog:loggingPrefs",{"browser":"ALL"})
with webdriver.Chrome(options=opts,service=Service(sys.argv[1])) as browser:
    browser.get((folder/"evidence.html").as_uri())
    def el(name):
        return browser.find_element(By.ID,name)
    obj=json.loads(el("data").get_attribute("textContent"))
    assert obj==dict(reports=audit["electrical"]["observations"],thermal=audit["replay"]["sensitivity"])
    for width in [1280,375]:
        browser.execute_cdp_cmd("Emulation.setDeviceMetricsOverride",
                                dict(width=width,height=1450 if width<400 else 960,
                                     deviceScaleFactor=1,mobile=width<400))
        browser.refresh()
        assert browser.execute_script("return innerWidth")==width
        # OPTIONAL_CAPTURE
        for row in obj["reports"]:
            data=browser.execute_script("""
              const get=id=>document.getElementById(id);
              get("cell").value=arguments[0];get("drive").value=arguments[1];
              get("drive").dispatchEvent(new Event("change"));
              return [document.documentElement.scrollWidth<=innerWidth,get("elapsed").textContent,
                  Array.from(document.querySelectorAll(".bar"),e=>[e.querySelector("b").textContent,
                    parseFloat(e.querySelector("i").style.width),parseFloat(e.querySelector("i").style.left)])];
            """,row["source"][-6:-4],str(row["nominal_a"]))
            assert data[0] and f"{-row['signed_time_s']:.1f} s earlier" in data[1]
            for (text,extent,start),voltage in zip(data[2],row["signed_voltage_v"],strict=True):
                assert text==f"{voltage*1000:+.2f} mV"
                expected=50000*abs(voltage)/(110 if row["nominal_a"]==5 else 5)
                assert isclose(extent,expected,abs_tol=1e-4)
                assert isclose(start,50-expected if voltage<0 else 50,abs_tol=1e-4)
        readings=browser.execute_script("""
            const t=document.getElementById("margin");
            const capture=()=>[document.getElementById("value").textContent,
                               document.getElementById("policy").textContent];
            const samples=Array.from({length:2001},(_,x)=>{
              t.value=x;t.dispatchEvent(new Event("input"));return capture();
            });
            return samples.concat(Array.from(document.querySelectorAll("button"),b=>{b.click();return capture()}));
        """)
        for (reading,decision),x in zip(readings,[*range(2001),0,26,27,1647],strict=True):
            assert reading==f"+{x} mK"
            assert decision==f"The screen selects {9 if x<27 else 7 if x<1647 else 5} W to 3 V"
    assert not [item for item in browser.get_log("browser") if item["level"]=="SEVERE"]
    print(browser.capabilities["browserVersion"],"48 voltage differences, 12 times, 4010 choices")
