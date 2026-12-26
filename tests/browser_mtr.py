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
        page.get_by_text("База и модель работают", exact=True).wait_for(timeout=120000)
        with page.expect_response(lambda response: response.url.endswith('/search/compare')) as call:
            page.get_by_label("Поисковый запрос").fill("индексы PostgreSQL")
            page.get_by_role("button", name="Найти", exact=True).click()
        data = call.value.json()
        for strategy, name in (("sparse", "По словам"), ("dense", "По смыслу"), ("hybrid", "Гибрид")):
            assert data["strategies"][strategy]["status"] == "ok" and data["strategies"][strategy]["results"]
            page.get_by_role("button", name=name, exact=True).click()
            assert page.locator('.hits li button').count() == data["strategies"][strategy]["returned_count"]
        page.wait_for_timeout(3000)
        page.screenshot(path=args.output / 'search.png', full_page=False)
        page.get_by_role('button', name='Три неба', exact=True).click()
        page.locator('.sky-name').nth(2).wait_for()
        page.wait_for_timeout(3000)
        page.screenshot(path=args.output / 'comparison.png', full_page=False)
        page.get_by_role("button", name="Гибрид", exact=True).click()
        page.locator('.hits li button').first.click()
        page.locator('.note-text').wait_for()
        assert page.locator('.note-text').inner_text().strip()
        page.wait_for_timeout(2000)
        page.screenshot(path=args.output / 'note_detail.png', full_page=False)
        page.get_by_role('button', name='Закрыть', exact=True).click()
        page.get_by_role('button', name='Все заметки', exact=True).click()
        page.locator('.rows li').first.wait_for()
        assert page.locator('.rows li').count() == 120
        page.screenshot(path=args.output / 'notes.png', full_page=False)
        page.goto(args.url + '/docs')
        page.locator('.opblock').first.wait_for(timeout=60000)
        page.screenshot(path=args.output / 'swagger.png', full_page=True)
        browser.close()
    print('PASS: live browser search (three strategies), comparison, source note, 120-note list and Swagger UI')


if __name__ == '__main__':
    main()
