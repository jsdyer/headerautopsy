"""Check the dated examples, editable inputs and stale-result handling."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import tempfile
import threading
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

def main():
    with tempfile.TemporaryDirectory() as temporary:
        shutil.copytree(ROOT / 'dist', Path(temporary) / 'headerautopsy')
        server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=temporary))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch()
                page = browser.new_page(viewport={'width': 1280, 'height': 900})
                errors = []
                page.on('pageerror', lambda error: errors.append(str(error)))
                base = f'http://127.0.0.1:{server.server_port}/headerautopsy/'
                page.goto(base + 'http-response-headers/')
                expect(page.locator('#report')).to_be_visible()
                expect(page.locator('#status-context')).to_contain_text('200')
                assert '19 November 2026' in page.locator('#worked-example').inner_text()
                page.goto(base + 'http-redirect-comparison/')
                expect(page.locator('#comparison')).to_be_visible()
                expect(page.locator('#baseline-context')).to_contain_text('301')
                expect(page.locator('#candidate-context')).to_contain_text('200')
                page.locator('#candidate').fill('HTTP/2 404\ncontent-type: text/plain')
                expect(page.locator('#comparison')).to_be_hidden()
                page.locator('#analyse').click()
                expect(page.locator('#candidate-context')).to_contain_text('404')
                page.locator('#clear').click()
                assert page.locator('#paste').input_value() == ''
                expect(page.locator('#comparison')).to_be_hidden()
                page.goto(base)
                expect(page.locator('#report')).to_be_visible()
                assert page.locator('#paste').input_value().startswith('HTTP/2 200')
                page.set_viewport_size({'width': 390, 'height': 844})
                assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
                page.goto(base + 'http-redirect-comparison/')
                expect(page.locator('#comparison')).to_be_visible()
                assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
                assert not errors, errors
                browser.close()
        finally:
            server.shutdown()
    print('Browser checks passed: default, deep links, edits, clear and mobile layout')

if __name__ == '__main__':
    main()
