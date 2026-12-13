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
folder=Path(__file__).resolve().parents[2]/"research/evidence/G06.03"
audit=json.loads((folder/"audit.json").read_bytes())
opts=webdriver.ChromeOptions()
for flag in ["--headless=new","--disable-background-networking","--disable-sync","--disable-default-apps","--no-first-run","--window-size=1280,1140"]:
    opts.add_argument(flag)
opts.set_capability("goog:loggingPrefs",{"browser":"ALL"})
with webdriver.Chrome(options=opts,service=Service(sys.argv[1])) as browser:
    browser.get((folder/"ions.html").as_uri())
    def el(name):
        return browser.find_element(By.ID,name)
    obj=json.loads(el("data").get_attribute("textContent"))
    def extract(row):
        req=row["request"]
        flows=[[f["role"],f["diffusion_mol_m2_s"],f["migration_mol_m2_s"],
                f["net_mol_m2_s"],f["current_a"]] for f in row["species"]]
        totals=[sum(f["ports"][i]["electrical_j"] for f in row["species"]) for i in [0,1]]
        return [req["regime"],req["drive"],req["left"],req["left_mv"],row["voltage_right_minus_left_v"],
                *flows,row["current_a"],row["chemical_j"],row["electrical_j"],row["dissipation_j"],
                row["equilibrium"],*totals]
    assert obj==[extract(r) for r in audit["examples"]]
    records={tuple(row[:4]):row for row in obj}
    for width in [1280,375]:
        browser.execute_cdp_cmd("Emulation.setDeviceMetricsOverride",dict(width=width,height=1450 if width<400 else 950,deviceScaleFactor=1,mobile=width<400))
        browser.refresh()
        assert browser.execute_script("return innerWidth")==width
        # OPTIONAL_CAPTURE
        rows=browser.execute_script("""
            const pick=(k,v)=>{const a=document.getElementById(k);a.value=v;a.dispatchEvent(new Event('change'))};
            const out=[];
            const value=id=>document.getElementById(id).textContent;
            const options=id=>Array.from(document.getElementById(id).options).map(o=>o.value);
            for(const medium of options("regime")){
              pick("regime",medium);
              for(const d of options("drive"))for(const c of options("levels"))for(const g of options("gauge")){
                  pick("drive",d);pick("levels",c);pick("gauge",g);
                  const fits=document.documentElement.scrollWidth<=innerWidth &&
                     Array.from(document.querySelectorAll('.line,.grid,.tools,label,table'))
                        .every(e=>e.scrollWidth<=e.clientWidth+1);
                  out.push([[medium,d,Number(c),Number(g)],fits,value("status"),
                      Array.from(document.querySelectorAll("#flows tr")).map(r=>[r.cells[1].textContent,r.cells[2].textContent]),
                      ["volt","current","chemical","electric","dissipation","left","right"].map(value)]);
              }
            }
            return out;
        """)
        assert len(rows)==len(records)==56 and {tuple(r[0]) for r in rows}==set(records)
        for key,fits,status,table,values in rows:
            expected=records[tuple(key)]
            assert fits,(width,key)
            assert (status=="Equilibrium")==expected[11]
            assert (status=="Salt flow at zero current")==(key[1]=="open" and key[2]!=500)
            for i,flow in enumerate(expected[5:7]):
                assert table[0][i].lower()==("mobile" if flow[0]=="mobile" else "fixed")
                for j,v in enumerate(flow[1:],1):
                    assert isclose(float(table[j][i]),v*1e6,rel_tol=5.1e-4)
            for k,(v,j) in enumerate(zip(values,(4,7,8,9,10,12,13),strict=True)):
                assert v.split()[1]==("mV" if k==0 else "µA" if k==1 else "µJ")
                assert isclose(float(v.split()[0]),expected[j]*(1e3 if k==0 else 1e6),rel_tol=5.1e-4)
    assert not [item for item in browser.get_log("browser") if item["level"]=="SEVERE"]
    print(browser.capabilities["browserVersion"],"112 selections and 1680 readouts checked")
