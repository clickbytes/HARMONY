"""Optional local review-page check. Provide a compatible installed ChromeDriver."""
import json
from pathlib import Path
import sys
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

if not __debug__ or len(sys.argv)!=2:
    raise SystemExit("use Python without -O and supply the ChromeDriver path")
folder=Path(__file__).resolve().parents[3]/"research/evidence/G07.02"
audit=json.loads((folder/"evaluation/score.json").read_bytes())
opts=webdriver.ChromeOptions()
for flag in ["--headless=new","--disable-background-networking","--disable-sync","--disable-default-apps","--no-first-run","--window-size=1280,1140"]:
    opts.add_argument(flag)
opts.set_capability("goog:loggingPrefs",{"browser":"ALL"})
with webdriver.Chrome(options=opts,service=Service(sys.argv[1])) as browser:
    browser.get((folder/"design.html").as_uri())
    def el(name):
        return browser.find_element(By.ID,name)
    obj=json.loads(el("data").get_attribute("textContent"))
    forecast=json.loads((folder/"forecast.json").read_bytes())
    direct=audit["observed"]
    assert obj==dict(combined=direct["combined"],spm=direct["spm"],spme=direct["spme"],
                     linear=forecast["linear"],nearest=forecast["nearest"],
                     development=forecast["development"]["combined"])
    count=0
    for width in [1280,375]:
        browser.execute_cdp_cmd("Emulation.setDeviceMetricsOverride",
                                dict(width=width,height=1450 if width<400 else 960,
                                     deviceScaleFactor=1,mobile=width<400))
        browser.refresh()
        assert browser.execute_script("return innerWidth")==width
        # OPTIONAL_CAPTURE
        for key,table in obj.items():
            probes=browser.execute_script("""
                const get=id=>document.getElementById(id);
                const sel=get("view");
                sel.value=arguments[0];sel.dispatchEvent(new Event("change"));
                const buttons=()=>Array.from(document.querySelectorAll("#matrix button"));
                return buttons().map((_,i)=>{
                    buttons()[i].click();
                    const tile=buttons()[i];
                    return [tile.dataset.key,tile.className,tile.textContent,
                        tile.getAttribute("aria-pressed")==="true",
                        document.documentElement.scrollWidth<=innerWidth &&
                          buttons().every(x=>x.scrollWidth<=x.clientWidth+1),
                        ...["volume","mass","temp","policy","sample","choice","judgement"].map(id=>get(id).textContent)];
                });
                """,key)
            cases={f"{r['mw']}-{r['mv']}":r for r in table["rows"]}
            assert sorted(x[0] for x in probes)==sorted(cases)
            for name,style,wh,pressed,fits,volume,mass,temp,policy,summary,best,note in probes:
                row=cases[name]
                bound=row["bounds"]
                assert fits and pressed
                first=table["choice"]==[row["mw"],row["mv"]]
                assert style==("best" if first else "passed" if row["computational_pass"] else "")
                assert wh==f"{bound['low_uwh']/1e6:.2f}"
                assert volume==f"{row['lower_wh_l']:.2f} Wh/L"
                assert mass==f"{row['wh_kg'][0]:.2f} Wh/kg"
                assert temp==f"{bound['hot_mk']/1000:.3f} K"
                assert ("Pareto frontier" in policy)==row["pareto"]
                assert f"{bound['low_uwh']/1e6:.4f}–{bound['high_uwh']/1e6:.4f}" in summary
                assert f"{bound['used_uah']/1e6:.4f} Ah" in summary
                w,v=table["choice"]
                assert f"{w/1000:g} W to {v/1000:g} V" in best
                if key!="development":
                    for group in ("linear","combined"):
                        b=next(r["bounds"] for r in obj[group]["rows"]
                               if (r["mw"],r["mv"])==(row["mw"],row["mv"]))
                        assert f"{b['low_uwh']/1e6:.4f}" in note
                        assert f"{b['hot_mk']/1000:.3f}" in note
                count+=1
    assert not [item for item in browser.get_log("browser") if item["level"]=="SEVERE"]
    print(browser.capabilities["browserVersion"],count,"policy selections across two widths")
