"""Optional local review-page check. Provide a compatible installed ChromeDriver."""
import json
from math import exp
from pathlib import Path
import sys
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

if not __debug__ or len(sys.argv)!=2:
    raise SystemExit("use Python without -O and supply the ChromeDriver path")
folder=Path(__file__).resolve().parents[3]/"research/evidence/G04.04"
audit=json.loads((folder/"audit.json").read_bytes())
opts=webdriver.ChromeOptions()
for flag in ["--headless=new","--disable-background-networking","--disable-sync","--disable-default-apps","--no-first-run","--window-size=1280,1140"]:
    opts.add_argument(flag)
opts.set_capability("goog:loggingPrefs",{"browser":"ALL"})
with webdriver.Chrome(options=opts,service=Service(sys.argv[1])) as browser:
    browser.get((folder/"split.html").as_uri())
    def el(name):
        return browser.find_element(By.ID,name)
    obj=json.loads(el("data").get_attribute("textContent"))
    assert obj == [audit["pooled"][k] for k in ("unequal","equal")]+audit["central_readings"][:5]
    for width in [1280,375]:
        browser.execute_cdp_cmd("Emulation.setDeviceMetricsOverride",dict(width=width,height=1450 if width<400 else 950,deviceScaleFactor=1,mobile=width<400))
        browser.refresh()
        assert browser.execute_script("return innerWidth")==width
        # OPTIONAL_CAPTURE
        rows=browser.execute_script("""
            const pick=(k,v,t)=>{const a=document.getElementById(k);a.value=v;a.dispatchEvent(new Event(t))};
            const out=[];
            for(const opt of document.getElementById('case').options){
              pick('case',opt.value,'change');
              for(let j=0;j<=100;j++){
                pick('split',j,'input');
                const values=['actual','fraction','distance','worst','point'].map(
                  id=>document.getElementById(id).textContent.split(' ')[0].replace('%',''));
                out.push([Number(opt.value), j, ...values,
                  document.getElementById('split').disabled,
                  document.querySelector('.result').dataset.blocked,
                  document.documentElement.scrollWidth<=innerWidth &&
                  Array.from(document.querySelectorAll('.line,.grid,.result,.toolbar,label'))
                       .every(e=>e.scrollWidth<=e.clientWidth+1)]);
              }
            }
            return out;
        """)
        assert len(rows)==707
        for index,j,actual,percent,distance,worst,point,locked,block,fits in rows:
            case=obj[index]
            lo,hi=case["slow_fraction_ppm"]
            f=(lo+(hi-lo)*j/100)/1e6
            val=f*exp(-1)+(1-f)*exp(-1 if index==1 else -3)
            mid=sum(case["remaining_a_fmol"])/2e15
            assert fits and locked==(lo==hi),(width,index,j)
            assert abs(float(percent)-100*f)<5.01e-7
            assert abs(float(actual)-val)<5.01e-10
            assert abs(float(distance)-abs(mid-val))<5.01e-10
            assert abs(float(worst)-case["minimax_error_fmol"][1]/1e15)<5.01e-10
            assert (block=="true")==(case["decision"]=="point_excluded")
            if block=="true":
                assert point=="None"
            else:
                assert abs(float(point)-case["supported_point_fmol"]/1e15)<5.01e-10
        browser.execute_script("document.getElementById('case').value='0';document.getElementById('case').dispatchEvent(new Event('change'))")
        for value in (0,50,100):
            browser.find_element(By.CSS_SELECTOR,f'[data-p="{value}"]').click()
            assert el("split").get_attribute("value")==str(value)
    assert not [item for item in browser.get_log("browser") if item["level"]=="SEVERE"]
    print(browser.capabilities["browserVersion"],"1414 display checks and six button checks passed")
