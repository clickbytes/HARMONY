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
folder=Path(__file__).resolve().parents[2]/"research/evidence/G06.02"
audit=json.loads((folder/"audit.json").read_bytes())
opts=webdriver.ChromeOptions()
for flag in ["--headless=new","--disable-background-networking","--disable-sync","--disable-default-apps","--no-first-run","--window-size=1280,1140"]:
    opts.add_argument(flag)
opts.set_capability("goog:loggingPrefs",{"browser":"ALL"})
with webdriver.Chrome(options=opts,service=Service(sys.argv[1])) as browser:
    browser.get((folder.parents[1]/"benchmarks/diffusion/column.html").as_uri())
    def el(name):
        return browser.find_element(By.ID,name)
    obj=json.loads(el("data").get_attribute("textContent"))
    def extract(row):
        return [row["elapsed_s"],row["concentration_mol_m3"],
                [v[0] for v in row["through_faces_mol"]],row["extent_mol"],row["species_mol"]]
    assert obj=={r["plan"]["profile"]:[extract(f) for f in r["frames"]] for r in audit["examples"]}
    for width in [1280,375]:
        browser.execute_cdp_cmd("Emulation.setDeviceMetricsOverride",dict(width=width,height=1450 if width<400 else 950,deviceScaleFactor=1,mobile=width<400))
        browser.refresh()
        assert browser.execute_script("return innerWidth")==width
        # OPTIONAL_CAPTURE
        rows=browser.execute_script("""
            const pick=(k,v,t)=>{const a=document.getElementById(k);a.value=v;a.dispatchEvent(new Event(t))};
            const out=[];
            const value=id=>document.getElementById(id).textContent;
            for(const opt of document.getElementById('profile').options){
              pick('profile',opt.value,'change');
              for(let j=0;j<7;j++){
                pick('clock',j,'input');
                for(let i=0;i<16;i++){
                  pick('cell',i+1,'input');
                  const fits=document.documentElement.scrollWidth<=innerWidth &&
                     Array.from(document.querySelectorAll('.line,.grid,.toolbar,label'))
                        .every(e=>e.scrollWidth<=e.clientWidth+1);
                  const bars=document.querySelectorAll("#plot .bar");
                  out.push([opt.value,i,j,fits,value("time"),value("number"),
                      [bars[2*i],bars[2*i+1]].map(bar=>Number(bar.getAttribute("height"))),
                      ["start","left","right","reaction","end","totalP","totalQ"].map(value)]);
                }
              }
            }
            return out;
        """)
        assert len(rows)==784
        for case,i,j,fits,clock,cell,bars,values in rows:
            t,c,f,e,s=obj[case][j]
            assert fits,(width,case,i,j)
            assert float(clock.split()[0])==t and cell==f"{i+1} of 16"
            assert all(isclose(a,196*b,rel_tol=1.e-12) for a,b in zip(bars,c[i],strict=True))
            expected=[obj[case][0][1][i][0]/16,f[i],-f[i+1],-e[i],c[i][0]/16,*s]
            for actual,ref in zip(values,expected,strict=True):
                assert isclose(float(actual),ref,rel_tol=5.1e-6),(actual,ref)
    assert not [item for item in browser.get_log("browser") if item["level"]=="SEVERE"]
    print(browser.capabilities["browserVersion"],"1568 cell selections, 3136 bars and 10976 readouts checked")
