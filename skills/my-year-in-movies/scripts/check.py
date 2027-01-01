#!/usr/bin/env python3
"""Look at every card on a phone and a computer: python3 check.py index.html shots/   (needs Playwright and Chrome)

Prints how many pixels each card scrolls, flags sideways overflow and page errors, and saves phone.png and computer.png.
"""
import base64, pathlib, shutil, sys
try: from playwright.sync_api import sync_playwright
except ImportError: raise SystemExit("Playwright isn't installed here. Open the page in any browser and check it at 390 and 1000 pixels wide.")

page, out = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
exe = next(filter(None, map(shutil.which, ("google-chrome", "chromium", "chromium-browser"))), None)
with sync_playwright() as p:
    b = p.chromium.launch(**({"executable_path": exe} if exe else {}))
    for name, w, h in (("phone", 390, 664), ("computer", 1000, 860)):
        g = b.new_page(viewport=dict(width=w, height=h)); g.on("pageerror", lambda x: print("PAGE ERROR", x)); g.goto(page.as_uri()); g.wait_for_timeout(300)
        rows = g.evaluate("[...document.querySelectorAll('section')].map(s=>[s.scrollHeight-s.clientHeight,s.scrollWidth-s.clientWidth])")
        print(name, " ".join(f"{i}:{y}" + ("  SIDEWAYS OVERFLOW" if x > 1 else "") for i, (y, x) in enumerate(rows, 1)))
        last = g.evaluate("(()=>{const s=document.querySelector('.share');return s?s.scrollHeight-s.clientHeight:null})()")
        if last is None: print("NO SHARE CARD at the end")
        elif last > 1: print(f"SHARE CARD is {last} pixels too tall for one {name} screen: shorten its lines")
        # photograph each card at its real size, then lay the pictures out as one contact sheet
        imgs = ""
        for i in range(len(rows)):
            g.evaluate("i=>{const d=document.getElementById('deck');d.style.scrollSnapType='none';d.scrollLeft=i*d.clientWidth}", i); g.wait_for_timeout(120)
            imgs += f'<img src="data:image/png;base64,{base64.b64encode(g.screenshot()).decode()}">'
        n = 6 if name == "phone" else 4; each = 300 if name == "phone" else 480
        sheet = b.new_page(viewport=dict(width=each * n, height=600)); sheet.set_content(f"<style>body{{margin:0;display:grid;grid-template-columns:repeat({n},{each}px)}}img{{width:100%;display:block}}</style>{imgs}"); sheet.wait_for_timeout(300)
        sheet.screenshot(path=str(out / f"{name}.png"), full_page=True)
    b.close()
