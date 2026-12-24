"""Browser smoke test against the running pilot API, with genuine screenshots."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8002")
    parser.add_argument("--browser", required=True, help="Path to installed Chromium or Chrome executable")
    parser.add_argument("--output", type=Path, default=Path("docs/mtr/evidence"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.browser, headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
        page.goto(args.url)
        page.get_by_text("Локальное подключение", exact=True).wait_for(timeout=120000)
        page.get_by_label("Поисковый запрос").fill("индексы PostgreSQL")
        for strategy in ("sparse", "dense", "hybrid"):
            page.get_by_label("Стратегия").select_option(strategy)
            with page.expect_response(lambda response: response.url.endswith('/search') and response.request.method == 'POST') as call:
                page.get_by_role("button", name="Найти", exact=True).click()
            result = call.value.json()
            assert result["status"] == "ok" and result["requested_strategy"] == strategy
            assert result["results"]
            page.locator('.result').first.wait_for()
        page.screenshot(path=args.output / 'search.png', full_page=False)
        page.get_by_role('button', name='Сравнение', exact=True).click()
        with page.expect_response(lambda response: response.url.endswith('/search/compare')) as call:
            page.get_by_role('button', name='Сравнить', exact=True).click()
        data = call.value.json()
        assert all(entry['status'] == 'ok' for entry in data['strategies'].values())
        page.locator('.column').nth(2).locator('.result').first.wait_for()
        page.screenshot(path=args.output / 'comparison.png', full_page=False)
        page.locator('.column').nth(2).locator('.result .link').first.click()
        page.locator('.note-body').wait_for()
        assert page.locator('.note-body').inner_text().strip()
        # A short note must start at the top of the page, not be centred vertically.
        assert page.locator('main').bounding_box()['y'] == 0
        page.screenshot(path=args.output / 'note_detail.png', full_page=False)
        page.get_by_role('button', name='Заметки', exact=True).click()
        page.locator('.notes article').first.wait_for()
        assert page.locator('.notes article').count() == 120
        page.screenshot(path=args.output / 'notes.png', full_page=False)
        page.goto(args.url + '/docs')
        page.locator('.opblock').first.wait_for(timeout=60000)
        page.screenshot(path=args.output / 'swagger.png', full_page=True)
        browser.close()
    print('PASS: live browser search (three strategies), comparison, source note, 120-note list and Swagger UI')


if __name__ == '__main__':
    main()
