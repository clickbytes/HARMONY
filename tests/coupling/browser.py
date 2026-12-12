"""Optional local review-page check. Provide a compatible installed ChromeDriver."""
import json
from math import log10
from pathlib import Path
import sys
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

if not __debug__ or len(sys.argv)!=2:
    raise SystemExit("use Python without -O and supply the ChromeDriver path")
folder=Path(__file__).resolve().parents[2]/"research/evidence/G05.02"
audit=json.loads((folder/"verified.json").read_bytes())
opts=webdriver.ChromeOptions()
for flag in ["--headless=new","--disable-background-networking","--disable-sync","--disable-default-apps","--no-first-run","--window-size=1280,1140"]:
    opts.add_argument(flag)
opts.set_capability("goog:loggingPrefs",{"browser":"ALL"})
with webdriver.Chrome(options=opts,service=Service(sys.argv[1])) as browser:
    browser.get((folder/"clocks.html").as_uri())
    def el(name):
        return browser.find_element(By.ID,name)
    obj=json.loads(el("data").get_attribute("textContent"))
    assert obj == audit["trends"]
    for width in [1280,375]:
        browser.execute_cdp_cmd("Emulation.setDeviceMetricsOverride",dict(width=width,height=1450 if width<400 else 950,deviceScaleFactor=1,mobile=width<400))
        browser.refresh()
        assert browser.execute_script("return innerWidth")==width
        # OPTIONAL_CAPTURE
        rows=browser.execute_script("""
            const pick=(k,v,t)=>{const a=document.getElementById(k);a.value=v;a.dispatchEvent(new Event(t))};
            const out=[];
            const value=id=>document.getElementById(id).textContent;
            for(const opt of document.getElementById('case').options){
              pick('case',opt.value,'change');
              for(const loc of document.getElementById('local').options){
                pick('local',loc.value,'change');
                for(let j=0;j<8;j++){
                  pick('frequency',j,'input');
                  const fits=document.documentElement.scrollWidth<=innerWidth &&
                     Array.from(document.querySelectorAll('.line,.grid,.readout,.toolbar,label'))
                        .every(e=>e.scrollWidth<=e.clientWidth+1);
                  for(let k=0;k<2;k++){
                    const pt=document.querySelectorAll('#chart polyline')[k].points.getItem(j);
                    out.push([opt.value,loc.value,j,k,Number(value("window")),value("error"+k),
                       value("status"+k),value("trials"+k),pt.x,pt.y,fits]);
                  }
                }
              }
            }
            return out;
        """)
        assert len(rows)==192
        for case,local,j,k,hz,error,status,work,x,y,fits in rows:
            plan=next(t for t in obj if t["case"]==case and t["local"]==list(map(int,local.split(",")))
                      and t["scheme"]==("explicit","implicit")[k])
            peak=plan["peak_errors_mol"][j]
            assert fits and 2**j==hz,(width,case,local,j)
            assert float(error.split()[0])==float(format(peak,".4e")) and error.endswith(" mol")
            assert work==format(plan["trials"][j],",")
            assert (status=="Within limit")==plan["at_limit"][j]
            assert x==62+j*62 and abs(y-(14+(-log10(peak)-1)*33))<2e-5
    assert not [item for item in browser.get_log("browser") if item["level"]=="SEVERE"]
    print(browser.capabilities["browserVersion"],"384 clock settings and plotted points checked")
