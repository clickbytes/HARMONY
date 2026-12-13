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
folder=Path(__file__).resolve().parents[3]/"research/evidence/G06.05"
audit=json.loads((folder/"final.json").read_bytes())
opts=webdriver.ChromeOptions()
for flag in ["--headless=new","--disable-background-networking","--disable-sync","--disable-default-apps","--no-first-run","--window-size=1280,1140"]:
    opts.add_argument(flag)
opts.set_capability("goog:loggingPrefs",{"browser":"ALL"})
with webdriver.Chrome(options=opts,service=Service(sys.argv[1])) as browser:
    browser.get((folder/"ports.html").as_uri())
    def el(name):
        return browser.find_element(By.ID,name)
    obj=json.loads(el("data").get_attribute("textContent"))
    assert obj==audit["examples"] and len(obj)==48
    for width in [1280,375]:
        browser.execute_cdp_cmd("Emulation.setDeviceMetricsOverride",
                                dict(width=width,height=1450 if width<400 else 960,
                                     deviceScaleFactor=1,mobile=width<400))
        browser.refresh()
        assert browser.execute_script("return innerWidth")==width
        # OPTIONAL_CAPTURE
        for row in obj:
            domain,left,right,side=row["case"]
            salt=domain=="slab"
            probes=browser.execute_script("""
                const get=id=>document.getElementById(id);
                const set=(id,x,e="input")=>{
                     get(id).value=x;
                     get(id).dispatchEvent(new Event(e,{bubbles:true}));
                };
                set("domain",arguments[0],"change");
                set("left",arguments[1]);
                set("right",arguments[2]);
                set("side",arguments[3]);
                return Array.from({length:6},(_,i)=>{
                   set("step",i);
                   const fits=document.documentElement.scrollWidth<=innerWidth &&
                     Array.from(document.querySelectorAll('.port, .ports>div, .summary div, .toolbar label, .center b'))
                     .every(e=>e.scrollWidth<=e.clientWidth+1);
                   return [fits,get("side").disabled,
                     Array.from(document.querySelectorAll('.ports strong,.center b')).map(e=>e.textContent),
                     Array.from(document.querySelectorAll('.dir')).map(e=>e.textContent),
                     Array.from(document.querySelectorAll('.bar i')).map(e=>parseFloat(e.style.width)),
                     ["time","moved","charge","loss"].map(k=>get(k).textContent)];
                });
                """,domain,left,right,side)
            for view,(t,w,*lanes) in zip(probes,row["frames"],strict=True):
                fits,disabled,values,directions,bars,totals=view
                assert fits and disabled==salt
                c,unit=(1,"mol/m³") if salt else (1000,"µM")
                expected=[]
                for i,(cl,cr,f,_,_) in enumerate(lanes):
                    expected+=[(cl*c,unit),(abs(f)*(1e12 if salt else 1e18),"pmol/s" if salt else "amol/s"),(cr*c,unit)]
                    assert directions[i]==("Right →" if f>0 else "← Left" if f<0 else
                                           "Blocked" if i and not salt else "Balanced")
                    assert isclose(bars[2*i],100*c*cl,rel_tol=5.1e-6)
                    assert isclose(bars[2*i+1],100*c*cr,rel_tol=5.1e-6)
                expected+=[(t,"s"),(lanes[0][3]*(1e6 if salt else 1e18),"µmol" if salt else "amol"),
                           (lanes[0][4]+lanes[1][4],"C"),(w*(1e3 if salt else 1e15),"mJ" if salt else "fJ")]
                for raw,(x,u) in zip(values+totals,expected,strict=True):
                    value,label=raw.split()
                    assert u==label and isclose(float(value),x,rel_tol=5.1e-6)
    assert not [item for item in browser.get_log("browser") if item["level"]=="SEVERE"]
    print(browser.capabilities["browserVersion"],"576 views, 2304 bars, 5760 readouts, 1152 directions")
