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
folder=Path(__file__).resolve().parents[3]/"research/evidence/G05.03"
audit=json.loads((folder/"h2.json").read_bytes())
opts=webdriver.ChromeOptions()
for flag in ["--headless=new","--disable-background-networking","--disable-sync","--disable-default-apps","--no-first-run","--window-size=1280,1140"]:
    opts.add_argument(flag)
opts.set_capability("goog:loggingPrefs",{"browser":"ALL"})
with webdriver.Chrome(options=opts,service=Service(sys.argv[1])) as browser:
    browser.get((folder/"choice.html").as_uri())
    def el(name):
        return browser.find_element(By.ID,name)
    obj=json.loads(el("data").get_attribute("textContent"))
    groups=["Full","Fixed","Adaptive","Planned"]
    timing=json.loads((folder/"h3.json").read_bytes())["summary"]["timing"]
    assert obj["times"]==[[name,*[timing[name]["amortized_ns"][k] for k in ("low","median","high")]]
                          for name in groups]
    expected=[]
    for r in audit["examples"]:
        q=r["query"]
        expected.append([q["reading_ppm"],3 if q["rates"].startswith("1_and_3") else 1,
                         int(q["target"]!="Total"),int(q["tolerance"]!="Tight"),
                         r["eligibility"]["gates"],r["eligibility"]["error_fmol"],
                         [None if a is None else a["amount_mol"] for a in r["answers"]]])
    assert obj["samples"]==expected and obj["prices"]==audit["prices"]
    keys={(str(row[0]),*row[1:4]):row for row in expected}
    prices=audit["prices"]
    for width in [1280,375]:
        browser.execute_cdp_cmd("Emulation.setDeviceMetricsOverride",
                                dict(width=width,height=1550 if width<400 else 1000,
                                     deviceScaleFactor=1,mobile=width<400))
        browser.refresh()
        assert browser.execute_script("return innerWidth")==width
        # OPTIONAL_CAPTURE
        rows=browser.execute_script("""
        const get=k=>document.getElementById(k);
        const vals=k=>Array.from(get(k).options).map(o=>o.value);
        const out=[];
        for (const p of vals('info')) for (const r of vals('rate'))
         for (const t of vals('target')) for (const e of vals('tol')) for(const b of vals('budget')){
          get('info').value=p;get('rate').value=r;get('target').value=t;
          get('tol').value=e;get('budget').value=b;
          get('budget').dispatchEvent(new Event('change'));
          const fits=document.documentElement.scrollWidth<=innerWidth &&
              Array.from(document.querySelectorAll('.row,.spread,aside,article,.bar,#answer'))
                .every(k=>k.scrollWidth<=k.clientWidth+1);
          out.push([JSON.parse(p),+r,+t,+e,+b,fits,get('panel').dataset.reason,get('answer').textContent,
                  Array.from(get("choices").children).map(k=>[k.children[1].textContent,k.lastChild.textContent])]);
        }
        return out;
        """)
        assert len(rows)==280
        labels=dict(WrongObservable="Total only",UnequalRates="Rates differ",
                    NeedsExactSplit="Needs exact split",PointExcluded="Error too large",
                    Unresolved="Unresolved")
        for p,r,t,e,b,fits,outcome,answer,cells in rows:
            row=keys[str(p),r,t,e]
            assert fits, (width,row)
            options=[(price,i) for i,price in enumerate(prices) if row[4][i]=="Eligible" and price<=b]
            best=min(options)[1] if options else None
            if best is not None:
                assert outcome=="selected" and answer.endswith(" mol")
                assert isclose(float(answer.split()[0]),row[-1][best],abs_tol=1e-14,rel_tol=0)
            else:
                assert outcome==("proof" if "PointExcluded" in row[4] else "cost")
            for i,(price,reason) in enumerate(cells):
                assert round(float(price)*1000)==prices[i]
                expect="Selected" if i==best else "Over budget" if prices[i]>b else "Eligible"
                assert reason==labels.get(row[4][i],expect)
        for key,bar in zip(groups,browser.find_elements(By.CSS_SELECTOR,".bar"),strict=True):
            assert f'{timing[key]["amortized_ns"]["median"]/1e6:.2f} ms' in bar.text
    assert not [item for item in browser.get_log("browser") if item["level"]=="SEVERE"]
    print(browser.capabilities["browserVersion"],"560 selections, 2240 decisions and 8 timing bars")
