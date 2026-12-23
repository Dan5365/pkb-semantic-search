"""Full live note lifecycle through the React UI on a dedicated empty test DB."""
import argparse
from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--url', required=True, help='API serving an empty dedicated test database')
    parser.add_argument('--browser', required=True)
    args = parser.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.browser, headless=True)
        page = browser.new_page(viewport={'width':1440,'height':1000})
        page.goto(args.url)
        page.get_by_text('Локальное подключение', exact=True).wait_for(timeout=120000)
        page.get_by_role('button', name='Заметки', exact=True).click()
        page.get_by_text('Пока нет заметок. Создайте первую.').wait_for()
        page.get_by_role('button', name='+ Новая заметка').click()
        page.get_by_label('Название', exact=True).fill('Проверка индекса PostgreSQL')
        page.get_by_label('Текст', exact=True).fill('Индекс pgvector ускоряет векторный поиск.')
        with page.expect_response(lambda r: r.url.endswith('/notes') and r.request.method=='POST') as call:
            page.get_by_role('button', name='Сохранить', exact=True).click()
        assert call.value.status == 201
        note = call.value.json()
        page.locator('.note-body').wait_for()
        page.get_by_role('button', name='Поиск', exact=True).click()
        page.get_by_label('Поисковый запрос').fill('индекс PostgreSQL')
        with page.expect_response(lambda r:r.url.endswith('/search')) as call:
            page.get_by_role('button',name='Найти',exact=True).click()
        assert call.value.json()['results'][0]['note_id']==note['note_id']
        page.locator('.result .link').first.click()
        page.locator('.note-body').wait_for()
        page.get_by_role('button',name='Редактировать',exact=True).click()
        page.get_by_label('Текст',exact=True).fill('Обновлённая заметка о полнотекстовом поиске.')
        with page.expect_response(lambda r:r.request.method=='PUT') as call:
            page.get_by_role('button',name='Сохранить',exact=True).click()
        assert call.value.status==200 and call.value.json()['revision']==2
        page.locator('.note-body').wait_for()
        page.get_by_role('button',name='Сравнение',exact=True).click()
        page.get_by_label('Поисковый запрос').fill('полнотекстовый поиск')
        with page.expect_response(lambda r:r.url.endswith('/search/compare')) as call:
            page.get_by_role('button',name='Сравнить',exact=True).click()
        assert all(result['results'][0]['note_id']==note['note_id'] for result in call.value.json()['strategies'].values())
        page.locator('.column').nth(2).locator('.result .link').first.click()
        page.locator('.note-body').wait_for()
        page.once('dialog',lambda dialog:dialog.accept())
        with page.expect_response(lambda r:r.request.method=='DELETE') as call:
            page.get_by_role('button',name='Удалить',exact=True).click()
        assert call.value.status==204
        page.get_by_text('Пока нет заметок. Создайте первую.').wait_for()
        browser.close()
    print('PASS: browser creates, searches, opens, edits, compares and deletes a real indexed note')


if __name__=='__main__':
    main()
