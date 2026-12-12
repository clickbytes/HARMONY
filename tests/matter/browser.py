"""Optional local review-page check. Provide a compatible installed ChromeDriver."""
import json
from pathlib import Path
import sys
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

if not __debug__ or len(sys.argv)!=2:
    raise SystemExit("use Python without -O and supply the ChromeDriver path")
folder=Path(__file__).resolve().parents[2]/"research/evidence/G02.07"
audit=json.loads((folder/"audit.json").read_bytes())
opts=webdriver.ChromeOptions()
for flag in ["--headless=new","--disable-background-networking","--disable-sync","--disable-default-apps","--no-first-run","--window-size=1280,1140"]:
    opts.add_argument(flag)
opts.set_capability("goog:loggingPrefs",{"browser":"ALL"})
with webdriver.Chrome(options=opts,service=Service(sys.argv[1])) as browser:
    browser.get((folder/"context.html").as_uri())
    def el(name):
        return browser.find_element(By.ID,name)
    obj=json.loads(el("data").get_attribute("textContent"))
    assert obj["states"] == audit["Q-0005"]["subsets"]
    assert obj["links"] == audit["replay"]["common_sources"]

    def describe(label):
        kind, _, values = label.partition(":")
        return kind.title() + (" · " + values.replace(",", ", ") if values else "")

    for width in [1280,375]:
        browser.execute_cdp_cmd("Emulation.setDeviceMetricsOverride",dict(width=width,height=1690 if width<400 else 1160,deviceScaleFactor=1,mobile=width<400))
        browser.refresh()
        assert browser.execute_script("return innerWidth")==width
        assert el("count").text=="3 of 18 states remain"
        assert el("common").text=="Y"
        # OPTIONAL_CAPTURE
        rows=browser.execute_script("""
            const boxes=Array.from(document.querySelectorAll('#facts input'));
            const room=()=>document.documentElement.scrollWidth===document.documentElement.clientWidth;
            return Object.keys(JSON.parse(document.getElementById('data').textContent).states).map(key=>{
              boxes.forEach((box,i)=>box.checked=key[i]==="1");
              boxes[0].dispatchEvent(new Event('change'));
              return [key,room(),document.querySelectorAll("#counts .on").length,
                 ...['count','answer','m','v','E','p','r'].map(id=>document.getElementById(id).textContent)];
            });
        """)
        assert len(rows)==16
        for key,fits,n,count,answer,*fields in rows:
            expected=obj["states"][key]
            assert fits and n==expected["worlds"] and count==f"{n} of 18 states remain"
            assert answer==describe(expected["q"])+(" e" if n else "")
            assert fields==[describe(expected[k]) for k in ("m","v","E","p","r")]
        el("reset").click()
        assert el("count").text=="18 of 18 states remain"
        observed=browser.execute_script("""
            const left=document.getElementById('left'),right=document.getElementById('right'),result={};
            for(const a of left.options)for(const b of right.options){
              left.value=a.value; right.value=b.value; right.dispatchEvent(new Event('change'));
              result['shared_'+left.value+'_'+right.value]=document.getElementById('common').textContent;
            }
            return result;
        """)
        assert observed=={k:", ".join(v) or "None recorded" for k,v in obj["links"].items()}
    assert not [item for item in browser.get_log("browser") if item["level"]=="SEVERE"]
    print(browser.capabilities["browserVersion"],"32 subsets, 128 source pairs and two resets verified")
