"""Local-only integration tests. Test video and page are generated outside deployed assets."""
import shutil,subprocess,tempfile,time
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]/'www'
def wait(page,expr,timeout=20):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        if page.evaluate(expr): return
        page.wait_for_timeout(100)
    raise AssertionError(expr+' | '+page.locator('#error').inner_text())
with tempfile.TemporaryDirectory() as d:
    root=Path(d);shutil.copytree(ROOT,root,dirs_exist_ok=True)
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','lavfi','-i','testsrc2=size=360x640:rate=24','-t','12','-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',str(root/'fixture.mp4')],check=True)
    (root/'fixture.html').write_text('<!doctype html><title>Authorized local test</title><p>Local browser test</p>')
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=d))
    Thread(target=server.serve_forever,daemon=True).start()
    origin=f'http://127.0.0.1:{server.server_port}'
    try:
        with sync_playwright() as p:
            chrome=shutil.which('google-chrome') or shutil.which('chromium')
            browser=p.chromium.launch(headless=True,**({'executable_path':chrome} if chrome else {}))
            c=browser.new_context(service_workers='block',viewport={'width':412,'height':860})
            c.route('**/*',lambda r:r.continue_() if urlsplit(r.request.url).netloc==urlsplit(origin).netloc and urlsplit(r.request.url).scheme=='http' else r.abort())
            if hasattr(c,'route_web_socket'):c.route_web_socket('**/*',lambda ws:ws.close())
            page=c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(origin+'/')
            def load(url):
                page.locator('#url').fill(url);page.locator('#load').click()
            load('javascript:alert(1)');expect(page.locator('#error')).to_contain_text('valid HTTPS')
            load(origin+'/fixture.mp4');wait(page,"document.querySelector('#video').readyState >= 2")
            page.locator('#play').click();wait(page,"document.querySelector('#video').currentTime > .1")
            for n in (100,500,1000,2500,5000,10000):
                page.locator('#count').fill(str(n));page.locator('#fit').click();expect(page.locator('#visible')).to_have_text(str(n),timeout=15000)
            page.locator('#pause').click();assert page.locator('#video').evaluate('(v)=>v.paused')
            page.locator('#seek').fill('500');wait(page,"document.querySelector('#video').currentTime > 5")
            page.locator('#stop').click();wait(page,"document.querySelector('#video').currentTime < .2")
            page.locator('#removeDisplay').click();expect(page.locator('#count')).to_have_value('9999')
            page.locator('#addDisplay').click();expect(page.locator('#count')).to_have_value('10000')
            load(origin+'/fixture.html');expect(page.locator('#playerMount iframe')).to_have_count(1);expect(page.locator('#syncState')).to_contain_text('0 mirrored followers')
            page.locator('#back').click();wait(page,"document.querySelector('#video').readyState >= 2");expect(page.locator('#playerMount iframe')).to_have_count(0)
            page.locator('#forward').click();expect(page.locator('#playerMount iframe')).to_have_count(1)
            page.locator('#refreshMedia').click();expect(page.locator('#playerMount iframe')).to_have_count(1)
            page.locator('#endSession').click();expect(page.locator('#url')).to_have_value('');expect(page.locator('#playerMount iframe')).to_have_count(0)
            assert page.evaluate("historyEntries.length===0 && !document.querySelector('#video').hasAttribute('src')")
            assert not errors,errors
            c.close();browser.close()
            print('PASS: real localhost video, all six display counts through 10000, playback, seek, stop, add/remove, single preview, back/forward/refresh, cleanup; no physical Android test.')
    finally:server.shutdown();server.server_close()
