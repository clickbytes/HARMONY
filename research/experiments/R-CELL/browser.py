"""Optional local review-page check. Provide a compatible installed ChromeDriver."""
import json
import subprocess
from pathlib import Path
import sys
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

if not __debug__ or len(sys.argv)!=3:
    raise SystemExit("use Python without -O and supply the ChromeDriver and binary paths")
folder=Path(__file__).resolve().parents[3]/"research/evidence/G07.01"
audit=json.loads((folder/"audit.json").read_bytes())
opts=webdriver.ChromeOptions()
for flag in ["--headless=new","--disable-background-networking","--disable-sync","--disable-default-apps","--no-first-run","--window-size=1280,1140"]:
    opts.add_argument(flag)
opts.set_capability("goog:loggingPrefs",{"browser":"ALL"})
with webdriver.Chrome(options=opts,service=Service(sys.argv[1])) as browser:
    browser.get((folder/"cell.html").as_uri())
    def el(name):
        return browser.find_element(By.ID,name)
    obj=json.loads(el("data").get_attribute("textContent"))
    refs=json.loads((folder/"pybamm.json").read_bytes())["runs"]
    assert set(obj)==set(audit["transfer"])
    count=0
    for width in [1280,375]:
        browser.execute_cdp_cmd("Emulation.setDeviceMetricsOverride",
                                dict(width=width,height=1450 if width<400 else 960,
                                     deviceScaleFactor=1,mobile=width<400))
        browser.refresh()
        assert browser.execute_script("return innerWidth")==width
        # OPTIONAL_CAPTURE
        for name,(u,d) in obj.items():
            raw=json.loads(subprocess.check_output([sys.argv[2],name,"3"],timeout=10))
            assert u==[[row[key] for key in ["s","v","a","k","ah","wh"]] for row in raw["samples"]]
            assert d==next(ref["samples"] for ref in refs if ref["case"]==name and ref["radial_cells"]==80)
            probes=browser.execute_script("""
                const get=id=>document.getElementById(id);
                const sel=get("duty"),field=get("t");
                sel.value=arguments[0];sel.dispatchEvent(new Event("change"));
                const points=Array.from({length:1+Number(field.max)},(_,i)=>{
                    field.value=i;field.dispatchEvent(new Event("input"));
                    return [get("when").textContent,get("numbers").textContent,get("temps").textContent,
                            document.documentElement.scrollWidth<=innerWidth,
                            get("chart").querySelector("polyline").points.length];
                });
                get("peak").click();
                return [points,...["when","uni","diff","delta","verdict"].map(id=>get(id).textContent)];
            """,name)
            rows,peak,left,right,diff,verdict=probes
            ref=audit["transfer"][name]
            assert len(rows)==ref["common"]
            assert peak==f"{ref['peak_s']/60:g} min"
            assert left==f"{u[-1][5]:.3f} Wh" and right==f"{d[-1][5]:.3f} Wh"
            assert diff==f"+{100*ref['relative_wh']:.2f}%" and f"{1000*ref['peak_v']:.2f} mV" in verdict
            for i,(time,volts,temps,fits,n) in enumerate(rows):
                assert fits and n==len(rows) and time==f"{u[i][0]/60:g} min"
                assert volts==f"{u[i][1]:.4f} V uniform  ·  {d[i][1]:.4f} V diffusion  ·  {1000*abs(u[i][1]-d[i][1]):.2f} mV apart"
                assert temps==f"{u[i][3]:.3f} K and {d[i][3]:.3f} K respectively"
                count+=1
    assert not [item for item in browser.get_log("browser") if item["level"]=="SEVERE"]
    print(browser.capabilities["browserVersion"],count,"shared readings across two widths")
