"""Run separately with Playwright and system Chromium installed."""
import json
import threading
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright, expect
from studio.server import Handler

def main():
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
            page=browser.new_page(accept_downloads=True)
            page.goto(f'http://127.0.0.1:{server.server_port}/bridge')
            expect(page.locator('#status')).to_have_text('Ready')
            page.select_option('#provider','codex');page.fill('#reported','text,runtime')
            page.click('#dispatch');expect(page.locator('#output')).to_contain_text('awaiting-host-verification')
            t=json.loads(page.locator('#output').inner_text())
            with page.expect_download() as d: page.click('#download')
            assert d.value.suggested_filename=='execution-contract.json'
            page.fill('#result',json.dumps({'task_id':t['task_id'],'status':'partial'}));page.click('#receive')
            expect(page.locator('#output')).to_contain_text('missing genome')
            page.select_option('#provider','reference');page.click('#dispatch');expect(page.locator('#output')).to_contain_text('local-reference')
            t=json.loads(page.locator('#output').inner_text());assert t['status']=='ready'
            browser.close()
        print('PASS: browser bridge dispatch, download, result rejection, reference negotiation')
    finally:
        server.shutdown();server.server_close()
if __name__=='__main__':main()
