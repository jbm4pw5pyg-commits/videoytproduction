import os,tempfile,threading,sys,pathlib,subprocess,shutil,time
from playwright.sync_api import sync_playwright
import server
from studio import Studio
from http.server import ThreadingHTTPServer
with tempfile.TemporaryDirectory() as d:
    server.app=Studio(d)
    srv=ThreadingHTTPServer(('127.0.0.1',0),server.Handler)
    srv.cloud=False;srv.hosts={'localhost','127.0.0.1'}
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    url='http://127.0.0.1:%s/'%srv.server_port
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--disable-dev-shm-usage','--disable-background-networking'])
        page=browser.new_page(viewport={'width':1360,'height':845},accept_downloads=True)
        page.set_default_timeout(10000)
        page.on('pageerror',lambda e:print('ERROR',e,flush=True))
        page.on('console',lambda msg:print(msg.type,msg.text,flush=True) if msg.type=='error' else None)
        page.goto(url)
        page.wait_for_function('() => document.getElementById("full").textContent!=="0:00"')
        page.wait_for_timeout(320)
        page.screenshot(path='.ui.png',full_page=True)
        page.click('#sample')
        page.wait_for_function('() => document.querySelector("audio").currentTime>.08')
        page.click('#sample')
        page.click('#pick')
        page.locator('.vrow button:first-child').nth(1).click()
        assert page.inner_text('#name')=='Miles'
        page.click('#new')
        page.fill('#script',"A cold wind swept across the bay.\nThe boat had vanished.")
        page.fill('#title','The missing boat')
        page.reload()
        page.wait_for_function('() => document.getElementById("title").value==="The missing boat"')
        page.click('#generate')
        page.wait_for_function('() => document.getElementById("badge").textContent==="1"',timeout=75000)
        page.click('#archive')
        page.screenshot(path='.uilib.png',full_page=True)
        page.click('#export')
        for i in range(4):
            with page.expect_download() as ex:page.locator('a.action').nth(i).click()
            file=ex.value.path()
            print(ex.value.suggested_filename, file.stat().st_size,flush=True)
            assert file.stat().st_size>40
        page.click('#close')
        page.click('#back')
        page.set_viewport_size({'width':393,'height':850})
        page.wait_for_timeout(300)
        page.screenshot(path='.uimob.png',full_page=True)
        assert page.evaluate('document.documentElement.scrollWidth <= 393')
        page.click('#archive');page.locator('.item button.ico').click();page.locator('#body button').last.click()
        page.wait_for_function('() => document.getElementById("badge").textContent==="0"')
        print('DONE',flush=True)
        browser.close()
    srv.shutdown()
