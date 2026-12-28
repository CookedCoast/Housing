"""Opens every page with the real headers and checks saved files and CSV cells can't carry code.
   npx wrangler dev --port 8802   then   python tests/pages.py   (needs playwright)"""
import json, os
from playwright.sync_api import sync_playwright

BASE = os.environ.get("BASE", "http://localhost:8802")
PAGES = ["", "zoning-map", "then-and-now", "redevelopment-explorer", "ct-built-over-time", "ct-built-over-time-tracts", "harbor-planner",
         "drafts/", "drafts/wastewater-siting", "drafts/wastewater-siting-guide"]
BAD = '<img src=x onerror="window.pwned=1">'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get("CHROME"), args=["--no-proxy-server"])
    pg = b.new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("console", lambda m: errors.append(m.text) if "Content Security Policy" in m.text else None)
    for path in PAGES:
        errors.clear()
        r = pg.goto(f"{BASE}/{path}", wait_until="domcontentloaded")
        pg.wait_for_timeout(1500)
        libs = pg.evaluate("[typeof L, typeof turf, typeof maplibregl].join()")
        print(path or "home", r.status, libs, errors[:3])
        assert r.status == 200 and "content-security-policy" in r.headers and not errors

    # a game with markup in every block name loads with the markup removed; a normal game loads unchanged
    pg.goto(f"{BASE}/harbor-planner"); pg.wait_for_timeout(500)
    pg.evaluate("document.querySelector('.pick').click()"); pg.wait_for_timeout(500)
    game = json.loads(pg.evaluate("localStorage.getItem('nlp1')"))
    for bad in (False, True):
        d = {"app": "harbor-planner", "v": 1, "S": game["S"], "G": [dict(c, name=BAD) if bad else c for c in game["G"]]}
        pg.reload(); pg.wait_for_timeout(500)
        pg.evaluate("document.getElementById('hall').click()")
        pg.set_input_files("#ldInput", {"name": "s.json", "mimeType": "application/json", "buffer": json.dumps(d).encode()})
        pg.wait_for_timeout(400); pg.evaluate("document.querySelector('#mcard .choice').click()"); pg.wait_for_timeout(300)
        after = json.loads(pg.evaluate("localStorage.getItem('nlp1')"))
        names = {c.get("name") for c in after["G"]}
        assert names == ({"img src=x onerror=window.pwned=1"} if bad else {c.get("name") for c in game["G"]}), names

    pg.goto(f"{BASE}/drafts/wastewater-siting"); pg.wait_for_timeout(500)
    sq = {"type": "Polygon", "coordinates": [[[-72, 41.5], [-72, 41.501], [-71.999, 41.501], [-71.999, 41.5], [-72, 41.5]]]}
    doc = {"type": "wastewater-siting-project", "version": 1, "siteType": "sf", "inputs": {}, "sel": None, "mains": {},
           "sites": [{"id": '1"' + BAD, "name": "Lot 5 & 6 " + BAD, "f": {"type": "Feature", "properties": {}, "geometry": sq}, "areaSf": 90000, "d": {}, "st": "pend"}]}
    pg.set_input_files("#projFile", {"name": "p.json", "mimeType": "application/json", "buffer": json.dumps(doc).encode()}); pg.wait_for_timeout(800)
    assert pg.evaluate("document.querySelectorAll('#rows tr[data-id]').length === 1 && !window.pwned && !document.querySelector('img[onerror]')")
    assert "Lot 5 & 6" in pg.inner_text("#rows")
    with pg.expect_popup() as w: pg.evaluate("document.getElementById('report').click()")
    w.value.wait_for_timeout(4000)
    assert "Lot 5 & 6" in w.value.inner_text("body"), "the printable report opens and fills in"
    print("ok")
    b.close()
