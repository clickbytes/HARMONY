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
folder=Path(__file__).resolve().parents[2]/"research/evidence/G06.01"
audit=json.loads((folder/"audit.json").read_bytes())
opts=webdriver.ChromeOptions()
for flag in ["--headless=new","--disable-background-networking","--disable-sync","--disable-default-apps","--no-first-run","--window-size=1280,1140"]:
    opts.add_argument(flag)
opts.set_capability("goog:loggingPrefs",{"browser":"ALL"})
with webdriver.Chrome(options=opts,service=Service(sys.argv[1])) as browser:
    browser.get((folder/"equilibrium.html").as_uri())
    def el(name):
        return browser.find_element(By.ID,name)
    obj=json.loads(el("data").get_attribute("textContent"))
    def observables(row):
        rate=row["rates_mol_m3_s"]
        gibbs=row["reaction_gibbs_j_mol"]
        return [row["elapsed_ms"]/1000,row["concentration_mol_m3"][-1],
                rate["forward"],rate["reverse"],rate["net"],row["heat_into_solution_j"],
                row["heat_into_bath_j"],gibbs["finite"] if isinstance(gibbs,dict) else gibbs]
    assert obj=={key:[[observables(s) for s in r["samples"]] for r in p["examples"]]
                 for key,p in audit["profiles"].items()}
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
              for(let i=0;i<3;i++){
                pick('prep',i,'change');
                for(let j=0;j<11;j++){
                  pick('clock',j,'input');
                  const fits=document.documentElement.scrollWidth<=innerWidth &&
                     Array.from(document.querySelectorAll('.line,.grid,.rate,.toolbar,label'))
                        .every(e=>e.scrollWidth<=e.clientWidth+1);
                  out.push([opt.value,i,j,fits,value("direction"),
                      ["fbar","rbar"].map(k=>{
                        const bar=document.getElementById(k);
                        return [Number(bar.style.transform.slice(7,-1)),bar.getBoundingClientRect().width,
                            bar.parentElement.getBoundingClientRect().width];
                      }),
                      ["elapsed","product","forward","reverse","net","q","bath","dg"].map(value)]);
                }
              }
            }
            return out;
        """)
        assert len(rows)==66
        for case,i,j,fits,direction,bars,values in rows:
            expected=obj[case][i][j]
            assert fits,(width,case,i,j)
            assert (direction=="Rates balance")==(i==1)
            for (scale,pixels,full),rate in zip(bars,expected[2:4],strict=True):
                assert isclose(scale,4*rate,rel_tol=1.e-5),(case,i,j,bars,expected[2:4])
                assert abs(pixels-full*4*rate)<0.02,(case,i,j,pixels,full,rate)
            for actual,ref in zip(values,expected,strict=True):
                if isinstance(ref,str):
                    assert actual=={"positive_infinity":"+∞ J/mol","negative_infinity":"−∞ J/mol"}[ref]
                else:
                    assert isclose(float(actual.split()[0]),ref,rel_tol=5.1e-6),(actual,ref)
    assert not [item for item in browser.get_log("browser") if item["level"]=="SEVERE"]
    print(browser.capabilities["browserVersion"],"132 reaction settings and 1056 readings checked")
