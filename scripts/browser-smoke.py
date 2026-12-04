from playwright.sync_api import sync_playwright
import time,json
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':412,'height':850});errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
 page.set_content(open('www/index.html').read());page.locator('#files').set_input_files('www/demo.mp4');page.wait_for_timeout(1000);print('ready',page.locator('#status').inner_text(),page.locator('#error').inner_text());page.click('#play');page.wait_for_timeout(1000);print('time',page.locator('#time').inner_text(), 'renderer',page.locator('#engine').inner_text());assert page.evaluate('() => document.querySelector("#video").currentTime')>0
 results=[]
 for n in [100,500,1000,2500,5000,10000]:
  page.locator('#count').fill(str(n));page.wait_for_timeout(1600);r={'count':n,'visible':int(page.locator('#visible').inner_text()),'fps':float(page.locator('#fps').inner_text()),'metrics':page.locator('#metrics').inner_text()};results.append(r);print(r,flush=True)
 page.click('#pause');assert page.evaluate('() => document.querySelector("#video").paused');page.locator('#count').fill('25');page.wait_for_timeout(300);page.screenshot(path='preview.png',full_page=True);page.click('#stop');print('errors',errs,page.locator('#error').inner_text());assert not errs;assert results[-1]['visible']==10000;open('benchmark-results.json','w').write(json.dumps(results,indent=2));b.close()
