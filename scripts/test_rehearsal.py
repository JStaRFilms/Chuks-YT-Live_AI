"""Optional offline browser check. Requires Python Playwright and its Chromium binary."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from playwright.sync_api import Page


OVERLAY = Path(__file__).resolve().parents[1] / 'overlay'


def check_rehearsal(page: Page) -> None:
    requests = []
    page.on('request', lambda request: requests.append(request.url))
    page.on('websocket', lambda socket: requests.append(socket.url))
    page.clock.install(time='2026-01-01T00:00:00Z')
    page.clock.pause_at('2026-01-01T01:00:00Z')
    page.goto((OVERLAY / 'index.html').as_uri())
    button = page.get_by_role('button')
    avatar = page.locator('#avatar')
    lines = page.locator('#lines p')
    assert button.inner_text() == 'Play scene'
    assert avatar.get_attribute('class') == 'idle'

    button.click()
    assert avatar.get_attribute('class') == 'thinking'
    page.keyboard.press('Escape')
    page.clock.run_for(17000)
    assert lines.all_text_contents() == ['F9']
    assert avatar.get_attribute('class') == 'idle'

    button.click()
    page.clock.run_for(2100)
    assert avatar.get_attribute('class') == 'talking'
    button.click()
    page.clock.run_for(17000)
    assert lines.count() == 2
    assert avatar.get_attribute('class') == 'idle'

    button.click()
    page.clock.run_for(8100)
    assert avatar.get_attribute('class') == 'thinking'
    assert lines.last.inner_text() == '!chuks Any update?'
    page.clock.run_for(2000)
    assert avatar.get_attribute('class') == 'talking'
    assert 'two pixels' in lines.last.inner_text()
    page.clock.run_for(6000)
    assert page.locator('#status').inner_text() == 'Scene complete'
    assert avatar.get_attribute('class') == 'idle'
    assert lines.count() == 4

    button.click()
    assert lines.all_text_contents() == ['F9']
    page.evaluate("""() => addEventListener('pagehide', () => {
        sessionStorage.atShutdown = document.querySelector('#avatar').className;
    })""")
    page.reload()
    assert page.evaluate('sessionStorage.atShutdown') == 'idle'
    assert button.inner_text() == 'Play scene'
    assert all(url.startswith('file:') for url in requests), requests


def check_hosted_overlay(page: Page) -> None:
    # Fulfill both transports in-process. Do not start the mic-enabled app.
    page.route('https://overlay.invalid/*', lambda route: route.fulfill(
        path=OVERLAY / route.request.url.split('/')[-1]
    ))
    page.route_web_socket('wss://overlay.invalid/ws/avatar', lambda socket: socket.send(
        '{"state":"thinking"}'
    ))
    page.goto('https://overlay.invalid/index.html')
    page.wait_for_selector('#avatar.thinking')
    assert page.locator('main').count() == 0


if __name__ == '__main__':
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        context = browser.new_context(offline=True)
        errors = []
        context.on('weberror', lambda error: errors.append(error.error))
        check_rehearsal(context.new_page())
        check_hosted_overlay(context.new_page())
        assert not errors, errors
        browser.close()
