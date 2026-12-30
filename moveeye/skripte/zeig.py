import json
from playwright.sync_api import sync_playwright
M=json.load(open("mw.json")); B="http://127.0.0.1:8899"
with sync_playwright() as pw:
    br=pw.chromium.launch(args=["--no-proxy-server"])
    for n,w,h in (("hoch",390,844),("quer",844,390)):
        c=br.new_context(viewport={"width":w,"height":h},device_scale_factor=2,is_mobile=True,has_touch=True,http_credentials={"username":"admin","password":M["pw"]}); pg=c.new_page()
        pg.goto(B+"/",wait_until="domcontentloaded"); pg.wait_for_selector("#sv:not([hidden])",timeout=60000); pg.wait_for_function("document.querySelector('#sv-img').naturalWidth>0",timeout=60000)
        pg.wait_for_selector("#sv-mst:not([hidden])",timeout=40000); pg.wait_for_timeout(9000); pg.screenshot(path=f"z_{n}.png")
        if n=="hoch":
            pg.click("#sv-set-b"); pg.wait_for_selector("#sv-set select",timeout=30000); pg.wait_for_timeout(2500); pg.screenshot(path="z_einstellen.png"); pg.click("#sv-set .sv-sh button")
            pg.click("#sv-more-b"); pg.wait_for_timeout(1200); pg.screenshot(path="z_mehr.png")
        c.close()
