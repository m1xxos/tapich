"""Run after sh viewer/build.sh with Chrome installed."""
from pathlib import Path
import threading, functools, http.server
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops

root=Path(__file__).resolve().parents[1]
handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=root/'.build/site')
httpd=http.server.ThreadingHTTPServer(('127.0.0.1',0),handler)
threading.Thread(target=httpd.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{httpd.server_port}/'
with sync_playwright() as pw:
    chrome=pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
    page=chrome.new_page(viewport={'width':1300,'height':840})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    def load(suffix):
        page.goto(url+suffix)
        page.wait_for_selector('#status',state='hidden',timeout=15000)
        print(page.locator('#size').text_content())
    def snap(file):
        page.wait_for_timeout(250)
        page.screenshot(path=file)
        im=Image.open(file)
        im.thumbnail((520,410))
        im.save(root/'.build'/file.name)
    load('')
    snap(root/'.build/desktop.png')
    page.set_viewport_size({'width':390,'height':844})
    page.get_by_role('button',name='Гладкие').click()
    page.wait_for_selector('#status',state='hidden')
    assert 'plain=1' in page.url
    snap(root/'.build/mobile.png')
    page.get_by_role('button',name='Мишки').click()
    page.wait_for_selector('#status',state='hidden')
    assert 'bear=1' in page.url and 'plain' not in page.url
    assert page.locator('header a').bounding_box()['x']<340
    page.get_by_role('button',name='Снизу').click()
    page.get_by_role('button',name='Питание').click()
    snap(root/'.build/mobile-power.png')
    assert page.locator('.modes').bounding_box()['x']>=0
    page.get_by_role('button',name='С жабками').click()
    assert 'plain' not in page.url
    page.set_viewport_size({'width':1440,'height':1024})
    load('?render')
    for i,name in enumerate(['tapich','inside','exploded','underside','power','open']):
        page.locator('.modes button').nth(i).evaluate('b=>b.click()')
        snap(root/'docs'/f'{name}.png')
    page.locator('.modes button').first.evaluate('b=>b.click()')
    load('?render&bear=1')
    snap(root/'docs/bear.png')
    load('?render&plain=1')
    snap(root/'docs/plain.png')
    assert ImageChops.difference(Image.open(root/'.build/plain.png'),Image.open(root/'.build/tapich.png')).getbbox()
    for i in range(1,6):
        page.locator('.paints button').nth(i).evaluate('b=>b.click()')
        assert page.locator('.paints button[aria-pressed=true]').count()==1
    snap(root/'.build/dark.png')
    assert ImageChops.difference(Image.open(root/'.build/dark.png'), Image.open(root/'.build/tapich.png')).getbbox()
    load('?open=1')
    assert page.get_by_role('button',name='Открыть').get_attribute('aria-pressed')=='true'
    page.get_by_role('button',name='В сборе').click()
    assert 'open=' not in page.url
    load('?power=1')
    assert page.get_by_role('button',name='Питание').get_attribute('aria-pressed')=='true'
    assert page.locator('#size').text_content() in ('57 × 33.4 × 37.3 мм', '57 × 33.5 × 37.3 мм')
    assert not errors,errors
    chrome.close()
httpd.shutdown()
