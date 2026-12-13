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
folder=Path(__file__).resolve().parents[3]/"research/evidence/G06.04"
audit=json.loads((folder/"audit.json").read_bytes())
opts=webdriver.ChromeOptions()
for flag in ["--headless=new","--disable-background-networking","--disable-sync","--disable-default-apps","--no-first-run","--window-size=1280,1140"]:
    opts.add_argument(flag)
opts.set_capability("goog:loggingPrefs",{"browser":"ALL"})
with webdriver.Chrome(options=opts,service=Service(sys.argv[1])) as browser:
    browser.get((folder/"dimer.html").as_uri())
    def el(name):
        return browser.find_element(By.ID,name)
    obj=json.loads(el("data").get_attribute("textContent"))
    predictions=json.loads((folder/"forecast.json").read_bytes())["column"]["forecasts"]
    holdout=json.loads((folder/"holdout.json").read_bytes())["rows"]
    for i, row in enumerate(audit["comparison"]):
        band=predictions[i]["sampling_95"] if i<3 else None
        assert obj[i]==[row["time_ps"],row["seed_mean"],row["se"],row["diffusion"],
                        row["inertial"],row["error"],band,[r["attenuation"][i] for r in holdout]]
    for width in [1280,375]:
        browser.execute_cdp_cmd("Emulation.setDeviceMetricsOverride",
                                dict(width=width,height=1450 if width<400 else 960,
                                     deviceScaleFactor=1,mobile=width<400))
        browser.refresh()
        assert browser.execute_script("return innerWidth")==width
        # OPTIONAL_CAPTURE
        for zoom in [True,False]:
            if el("zoom").is_selected()!=zoom:
                el("zoom").click()
            for i,button in enumerate(browser.find_elements(By.CSS_SELECTOR,"nav button")):
                button.click()
                assert button.get_attribute("aria-pressed")=="true"
                probe=browser.execute_script("""
                   const get=id=>document.getElementById(id);
                   const svg=get("chart");
                   const fits=document.documentElement.scrollWidth<=innerWidth &&
                     Array.from(document.querySelectorAll('.line,.spread,nav,.legend,button'))
                     .every(e=>e.scrollWidth<=e.clientWidth+1);
                   return [fits,svg.viewBox.baseVal.width,
                     Array.from(svg.querySelectorAll('circle')).map(e=>Number(e.getAttribute("cx"))),
                     ["mean","se","pred","exact","error","band","status"].map(k=>get(k).textContent)]
                """)
                fits,span,xs,readout=probe
                assert fits and len(xs)==12
                for a,r in zip(readout[:5],obj[i][1:6],strict=True):
                    assert isclose(float(a),r,abs_tol=5.01e-6)
                assert ("Outside" in readout[6])==(i==3)
                assert readout[5]==("Excluded" if i==3 else " – ".join(f"{r:.4f}" for r in obj[i][6]))
                values=[*obj[i][7],*obj[i][3:5],*(obj[i][6] or [])]
                lo=(int((min(values)-0.007)*100)/100) if zoom else 0
                hi=((int((max(values)+0.007)*100)+1)/100) if zoom else 1
                for x,value in zip(xs,obj[i][7],strict=True):
                    assert isclose(lo+(x-41)*(hi-lo)/(span-59),value,abs_tol=1e-12)
    assert not [item for item in browser.get_log("browser") if item["level"]=="SEVERE"]
    print(browser.capabilities["browserVersion"],"16 views, 192 plotted points, 112 readouts")
