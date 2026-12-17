"""Validate the static public site without sending content or mail externally."""
import functools
import http.server
import pathlib
import struct
import subprocess
import sys
import threading
import unittest
import urllib.parse
import urllib.request
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parents[1]
PREFIX = ''  # served at the root of https://oshicanvas.oritsugu.com/
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}
PAGES = [pathlib.Path(prefix + page) for prefix in ['', 'en/']
         for page in ['index.html', 'guide/index.html', 'privacy/index.html', 'support/index.html']]


class Page(HTMLParser):
    def __init__(self, content):
        super().__init__(convert_charrefs=True)
        self.ids, self.links, self.stack, self.tags = [], [], [], []
        self.feed(content)
        assert not self.stack, f'Unclosed tags: {self.stack}'

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        assert tag not in {'script', 'iframe', 'form', 'object', 'embed'}, tag
        assert not any(k.startswith('on') for k in attrs), 'Inline event handler'
        if tag not in VOID:
            self.stack.append(tag)
        self.tags.append((tag, attrs))
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        for key in ['href', 'src']:
            if key in attrs:
                self.links.append(attrs[key])

    def handle_endtag(self, tag):
        assert self.stack and self.stack[-1] == tag, f'Unexpected closing tag: {tag}'
        self.stack.pop()


class SiteTests(unittest.TestCase):
    def test_oritsugu_brand_links_and_bilingual_launch_notice(self):
        import re
        for name in PAGES:
            content = (ROOT / name).read_text('utf-8')
            header = re.search(r'<header class="site-header".*?</header>', content, re.S).group()
            footer = re.search(r'<footer class="site-footer".*?</footer>', content, re.S).group()
            self.assertEqual(header.count('href="https://oritsugu.com/"'), 2)
            self.assertIn('oritsugu-lockup', footer)
            self.assertIn('ORITSUGU official website' if name.parts[0] == 'en' else 'ORITSUGU公式サイト', footer)
            self.assertIn('Meaningful moments. Made to last.' if name.parts[0] == 'en' else '大切な体験を、未来へ。', footer)
            self.assertNotIn('support@oritsugu.com', content)
            self.assertNotIn('個人で運営', content)
        for name in ['index.html', 'en/index.html']:
            content = (ROOT / name).read_text('utf-8')
            self.assertIn('id="oritsugu-news-title"', content)
            self.assertIn('datetime="2026-12-08"', content)
        artwork = (ROOT / 'assets/brand/oritsugu-horizontal-white.svg').read_text('utf-8')
        self.assertIn('viewBox="0 0 2168 512"', artwork)
        self.assertIn('<path', artwork)
        self.assertNotIn('<image', artwork)

    def test_shared_navigation_matches_generator_and_page_language(self):
        import re
        subprocess.run([sys.executable, str(ROOT / 'tools/site_layout.py'), '--check'],
                       check=True, capture_output=True, text=True)
        for name in PAGES:
            content = (ROOT / name).read_text('utf-8')
            english = name.parts[0] == 'en'
            kind = name.parent.name if name.parent.name in ('guide', 'support', 'privacy') else 'home'
            expected_labels = (['Home', 'Features', 'Guide', 'Free / Pro', 'Local storage', 'Support', 'Privacy', 'ORITSUGU', '日本語']
                               if english else ['ホーム', '機能紹介', '使い方', 'Free / Pro', 'データ保存', 'サポート', 'プライバシー', 'ORITSUGU', 'English'])
            for region in ('header', 'footer'):
                block = re.search(rf'<!-- shared:{region}:start -->(.*?)<!-- shared:{region}:end -->', content, re.S).group(1)
                navs = re.findall(r'<nav\b[^>]*>(.*?)</nav>', block, re.S)
                self.assertEqual(len(navs), 2 if region == 'header' else 1)
                for nav in navs:
                    self.assertEqual(re.findall(r'<a\b[^>]*>(.*?)</a>', nav), expected_labels)
                    anchors = [a for t, a in Page(nav).tags if t == 'a']
                    self.assertEqual(sum(a.get('aria-current') == 'page' for a in anchors), 1)
                    self.assertEqual(anchors[expected_labels.index('Support' if english else 'サポート')].get('aria-current'),
                                     'page' if kind == 'support' else None)
                    self.assertEqual(anchors[-1].get('hreflang'), 'ja' if english else 'en')
                    target = (ROOT / name.parent / anchors[-1]['href']).resolve()
                    other_root = ROOT if english else ROOT / 'en'
                    expected = other_root if kind == 'home' else other_root / kind
                    self.assertEqual(target, expected.resolve())
                if region == 'header':
                    self.assertEqual(block.count('<details class="mobile-menu">'), 1)
                    self.assertIn('<summary>', block)
                    self.assertIn('aria-hidden="true"', block)
                    self.assertNotIn('role="menu"', block)
                else:
                    self.assertIn('https://apps.apple.com/app/id6830176906', block)

    def test_privacy_contents_uses_single_semantic_numbering(self):
        import re
        for prefix in ('', 'en/'):
            content = (ROOT / prefix / 'privacy/index.html').read_text('utf-8')
            toc = re.search(r'<nav class="contents".*?</nav>', content, re.S).group()
            self.assertIn('<ol>', toc)
            labels = re.findall(r'<a\b[^>]*>(.*?)</a>', toc)
            self.assertEqual(len(labels), 13)
            self.assertTrue(all(not re.match(r'\d+\.', label) for label in labels))

    def test_structure_and_local_links(self):
        for name in PAGES:
            with self.subTest(page=str(name)):
                content = (ROOT / name).read_text('utf-8')
                page = Page(content)
                self.assertEqual(len(page.ids), len(set(page.ids)))
                self.assertEqual(sum(t == 'h1' for t, _ in page.tags), 1)
                lang = 'en' if name.parts[0] == 'en' else 'ja'
                self.assertIn(('html', {'lang': lang}), page.tags)
                alternates = {a.get('hreflang'): a.get('href') for t, a in page.tags
                              if t == 'link' and a.get('rel') == 'alternate'}
                self.assertEqual(set(alternates), {'ja', 'en'})
                self.assertTrue(any(t == 'a' and a.get('hreflang') == ('ja' if lang == 'en' else 'en')
                                    for t, a in page.tags))
                self.assertTrue(any(t == 'meta' and a.get('name') == 'viewport' for t, a in page.tags))
                self.assertTrue(any(t == 'title' for t, _ in page.tags))
                for link in page.links:
                    uri = urllib.parse.urlsplit(link)
                    if uri.scheme:
                        self.assertIn(uri.scheme, ['https', 'mailto'])
                        if uri.scheme == 'mailto':
                            self.assertEqual(link, 'mailto:oshicanvas@gmail.com')
                        continue
                    self.assertFalse(link.startswith('//'))
                    target = (ROOT / name.parent / urllib.parse.unquote(uri.path)).resolve() if uri.path else (ROOT / name).resolve()
                    self.assertTrue(target.is_relative_to(ROOT))
                    if target.is_dir():
                        target /= 'index.html'
                    self.assertTrue(target.is_file(), link)
                    if uri.fragment:
                        self.assertIn(uri.fragment, Page(target.read_text('utf-8')).ids)
                for marker in ['CONTACT_EMAIL', 'PUBLIC_DEVELOPER_NAME', 'YOUR_EMAIL', 'TODO']:
                    self.assertNotIn(marker, content)

    def test_guide_covers_v11_tasks_with_app_labels(self):
        import re
        sections = ['start', 'plans', 'live', 'tickets', 'reminders', 'widgets', 'multi', 'apple-calendar', 'backup', 'faq']
        labels = {
            'ja': ['かんたんスタート', '予定・記念日を追加', '記録帳に記録する', '既存の記録を関連付ける', '新しい記録を作って関連付ける',
                   '画像から入力する', 'この内容で1件登録する', '予定にする（通知・ウィジェット）', '通知を設定', '通知を解除',
                   '推し名・予定名を表示', '推しを切り替える', 'この推しだけ表示', 'Appleカレンダーに追加',
                   'アプリの内容をAppleの予定に反映', 'バックアップを作成', 'バックアップから復元', '購入を復元',
                   '終わった予定を記録しませんか', '記録する', '今はしない', 'この記録を複製'],
            'en': ['Quick Start', 'Add a plan or anniversary', 'Record in a notebook', 'Link existing records', 'Create a new linked record',
                   'Fill from image', 'Register one record with this content', 'Make it a plan (reminders, widget)', 'Set a reminder',
                   'Turn off reminder', 'Show favorite and event names', 'Switch favorite', 'Show only this oshi', 'Add to Apple Calendar',
                   'Apply app details to the Apple event', 'Create backup', 'Restore from backup', 'Restore purchases',
                   'Record an event that just ended?', 'Record', 'Not now', 'Duplicate this record'],
        }
        for lang, prefix in [('ja', ''), ('en', 'en/')]:
            content = (ROOT / prefix / 'guide/index.html').read_text('utf-8')
            page = Page(content)
            toc = re.search(r'<nav class="contents".*?</nav>', content, re.S).group()
            self.assertEqual(re.findall(r'href="#([^"]+)"', toc), sections)
            for section in sections:
                self.assertIn(section, page.ids)
            ui = {re.sub(r'<[^>]+>', '', m).replace('&amp;', '&') for m in re.findall(r'<b class="ui">(.*?)</b>', content)}
            for label in labels[lang]:
                self.assertIn(label, ui, (lang, label))
            for t, a in page.tags:
                if t == 'img':
                    self.assertTrue(a.get('alt', '').strip())
                    self.assertEqual(a.get('loading'), 'lazy')
                    self.assertTrue((ROOT / prefix / 'guide' / a['src']).resolve().is_file())
            for claim in ['自動で同期します', '確実に届', 'syncs automatically', 'always arrive']:
                self.assertNotIn(claim, content)

    def test_v12_release_content_and_pending_date(self):
        import re
        tokens = {'__V12_RELEASE_DATE_ISO__', '__V12_RELEASE_DATE_JA__', '__V12_RELEASE_DATE_EN__'}
        for prefix, lang in [('', 'ja'), ('en/', 'en')]:
            home = (ROOT / prefix / 'index.html').read_text('utf-8')
            support = (ROOT / prefix / 'support/index.html').read_text('utf-8')
            guide = (ROOT / prefix / 'guide/index.html').read_text('utf-8')
            self.assertNotIn('UNDER CONSIDERATION · V1.2', home)
            self.assertIn('今後の開発予定' if lang == 'ja' else 'COMING NEXT', home)
            self.assertIn('共有メニューからの保存を含め、現在のアプリ（v1.2）では提供していません' if lang == 'ja'
                          else 'including saving from the share menu, is available in the current app (v1.2)', home)
            self.assertIn('V1.2.0 NOW AVAILABLE', home)
            self.assertIn('id="v12"', support)
            self.assertIn('datetime="2026-12-17"', home)
            self.assertNotIn('12月29日', home)
            self.assertNotIn('December 29', home)
            self.assertIn('id="ended"', guide)
            for text in (home, support, guide):
                # v1.2.0 was released on 2026-12-17: no date placeholder may remain.
                self.assertEqual(re.findall(r'__V12_[A-Z_]+__', text), [])
                # Only the confirmed direction (1.1 -> 1.2) of backup compatibility is published.
                for claim in ['v1.2で作ったバックアップ', 'made in 1.2', 'v1.2で作成したバックアップ']:
                    self.assertNotIn(claim, text)
        privacy_dates = [(ROOT / p / 'privacy/index.html').read_text('utf-8') for p in ('', 'en/')]
        for text in privacy_dates:
            self.assertNotIn('__V12_', text)

    def test_navigation_contents_back_to_top_and_screenshots(self):
        import json
        import re
        css = (ROOT / 'styles.css').read_text('utf-8')
        self.assertFalse(re.search(r'min-width:\s*320px', css), 'body must not force a 320px minimum width')
        self.assertIn('position:sticky;top:0', css)
        self.assertIn('scroll-padding-top', css)
        self.assertIn('@supports (animation-timeline:view())', css)
        self.assertIn('@supports not (animation-timeline:view())', css)
        manifest = json.loads((ROOT / 'tools/guide_shots.json').read_text('utf-8'))
        for name in PAGES:
            with self.subTest(page=str(name)):
                content = (ROOT / name).read_text('utf-8')
                page = Page(content)
                kind = name.parent.name if name.parent.name in ('guide', 'support', 'privacy') else 'home'
                self.assertIn('<div id="top"></div>\n<header class="site-header">', content)  # not on the sticky header
                self.assertEqual(sum(1 for t, a in page.tags if t == 'a' and a.get('class') == 'to-top'
                                     and a.get('href') == '#top' and a.get('aria-label')), 1)
                if kind == 'home':
                    self.assertNotIn('has-toc', content)
                    continue
                self.assertIn('has-toc', re.search(r'<main\b[^>]*>', content).group())
                side = re.search(r'<nav class="contents" aria-label="[^"]+">(.*?)</nav>', content, re.S).group(1)
                fold = re.search(r'<details class="toc-fold"><summary>[^<]+</summary><nav aria-label="[^"]+">(.*?)</nav></details>',
                                 content, re.S).group(1)
                hrefs = re.findall(r'href="#([^"]+)"', side)
                self.assertTrue(hrefs)
                self.assertEqual(re.findall(r'href="#([^"]+)"', fold), hrefs)
                for target in hrefs:
                    self.assertRegex(content, rf'<section [^>]*id="{target}"')
                    self.assertIn(f'#{target}{{view-timeline-name:--toc-{target}}}', css)
                for region in re.findall(r'<!-- shots:[a-z0-9-]+:start -->(.*?)<!-- shots:', content, re.S):
                    for word in ('準備中', 'Coming soon', 'placeholder'):
                        self.assertNotIn(word, region)
                    self.assertEqual(region.count('<figure'), region.count('<img') // 2)
                lang = 'en' if name.parts[0] == 'en' else 'ja'
                shots = [(t, a) for t, a in page.tags if t == 'figure' and a.get('class') == 'shot']
                if kind == 'guide':
                    expected = [(key, i) for key, entries in manifest.items() if not key.startswith('_')
                                for i, e in enumerate(entries, 1)
                                if (ROOT / (e['image'].format(lang=lang) + '.png')).is_file()]
                    self.assertEqual([a['id'] for _, a in shots], [f'shot-{k}-{i}' for k, i in expected])
                    self.assertTrue(expected, 'guide should show the registered operation screenshots')
                else:
                    self.assertEqual(shots, [])
                for _, figure in shots:
                    zoom = figure['id'].replace('shot-', 'zoom-', 1)
                    self.assertIn(f'<a class="shot-open" href="#{zoom}">', content)
                    box = re.search(rf'<div class="lightbox" id="{zoom}">(.*?)</div>', content, re.S).group(1)
                    self.assertIn(f'<a class="lightbox-close" href="#{figure["id"]}">', box)
                for t, a in page.tags:
                    if t == 'source' and a.get('srcset'):
                        self.assertTrue((ROOT / name.parent / a['srcset']).resolve().is_file(), a['srcset'])
                    if t == 'img' and a.get('src', '').endswith('.png') and kind == 'guide':
                        self.assertTrue(a.get('width') and a.get('height'))
                        self.assertEqual(a.get('loading'), 'lazy')
                        self.assertIn(f'/screens/{lang}/', '/' + a['src'])

    def test_no_remote_styles_or_tracking(self):
        self.assertTrue((ROOT / '.nojekyll').is_file())
        css = (ROOT / 'styles.css').read_text('utf-8')
        self.assertNotIn('@import', css)
        self.assertNotIn('url(', css)
        self.assertIn('overflow-wrap: anywhere', css)
        self.assertIn(':focus-visible', css)
        self.assertRegex(css, r'min-height:\s*44px')
        for name in PAGES:
            page = Page((ROOT / name).read_text('utf-8'))
            styles = [a['href'] for t, a in page.tags if t == 'link' and a.get('rel') == 'stylesheet']
            self.assertEqual(len(styles), 1)
            self.assertFalse(urllib.parse.urlsplit(styles[0]).scheme)

    def test_privacy_matches_local_processing_and_update_collection(self):
        for prefix in ['', 'en/']:
            text = (ROOT / prefix / 'privacy/index.html').read_text('utf-8')
            for fragment in ['Apple Vision', 'Apple Foundation Models', 'iOS 26', 'iOS 27',
                             'Device ID', 'Crash Data', 'IP', 'Expo Updates',
                             '2026-12-04', 'oshicanvas@gmail.com']:
                self.assertIn(fragment, text)
            self.assertNotIn('画像からの入力には、Proと', text)
            self.assertNotIn('一切外部通信しない', text)
        self.assertIn('サーバーからのPush通知は使いません', (ROOT / 'privacy/index.html').read_text('utf-8'))
        self.assertIn('does not use server push notifications', (ROOT / 'en/privacy/index.html').read_text('utf-8'))
        self.assertIn('暗号化されていません', (ROOT / 'privacy/index.html').read_text('utf-8'))
        self.assertIn('not encrypted', (ROOT / 'en/privacy/index.html').read_text('utf-8'))

    def test_support_does_not_request_sensitive_ocr_or_purchases(self):
        text = (ROOT / 'support/index.html').read_text('utf-8')
        for fragment in ['結果不明', '新しい記録を作り直さない', 'OCR全文', '認証コード',
                         '通常はスクリーンショット', 'FreeとPro', 'iOS 26',
                         'Apple Intelligenceは不要', 'バックアップ', '購入の復元', 'oshicanvas@gmail.com',
                         'v1.1で作ったバックアップはv1.0では復元できません', '通知設定あり', 'メインの推し」とは別', '自動で同期しません']:
            self.assertIn(fragment, text)
        self.assertNotIn('画像からの入力にはProと', text)
        english = (ROOT / 'en/support/index.html').read_text('utf-8')
        for fragment in ['Free and Pro', 'iOS 26', 'does not require Apple Intelligence',
                         'Restore Purchases', 'replaces current app data',
                         'cannot be restored in 1.0', 'Reminder configured', 'separate from the Main Canvas', 'no automatic sync']:
            self.assertIn(fragment, english)

    def test_public_release_links_badges_and_upright_hero(self):
        import re
        import xml.etree.ElementTree as ET
        for name in [pathlib.Path('index.html'), pathlib.Path('en/index.html')]:
            content = (ROOT / name).read_text('utf-8')
            page = Page(content)
            for stale in ['審査待ち', 'COMING TO THE APP STORE', 'Coming Soon', 'Awaiting App Store review', 'not yet publicly available']:
                self.assertNotIn(stale, content)
            store_links = [a for t, a in page.tags if t == 'a' and urllib.parse.urlsplit(a.get('href', '')).hostname == 'apps.apple.com']
            self.assertEqual(len(store_links), 3)  # Hero, closing CTA, shared footer
            for link in store_links:
                self.assertEqual(link['href'], 'https://apps.apple.com/app/id6830176906')
                self.assertNotIn('target', link)
            self.assertTrue(store_links[0].get('aria-label'))
            badges = [a for t, a in page.tags if t == 'img' and a.get('class') == 'app-store-badge']
            self.assertEqual(len(badges), 1)
            badge = badges[0]
            self.assertTrue(badge.get('alt'))
            self.assertEqual(badge.get('height'), '40')
            svg = ET.parse(ROOT / name.parent / badge['src']).getroot()
            self.assertEqual(svg.tag, '{http://www.w3.org/2000/svg}svg')
            self.assertEqual(svg.get('viewBox').split()[-1], '40')
            self.assertNotIn('{http://www.w3.org/2000/svg}script', [e.tag for e in svg.iter()])
            self.assertIn('1,500', content)
        css = (ROOT / 'styles.css').read_text('utf-8')
        for rules in re.findall(r'[^{}]*\.hero-visual[^{}]*\{([^}]*)\}', css):
            self.assertNotIn('rotate(', rules)
        self.assertIn('.app-store-badge{display:block;height:44px;width:auto;', css)

    def test_landing_images_have_valid_files_dimensions_and_alternatives(self):
        for name in [pathlib.Path('index.html'), pathlib.Path('en/index.html')]:
            page = Page((ROOT / name).read_text('utf-8'))
            images = [attrs for tag, attrs in page.tags if tag == 'img' and attrs.get('src', '').endswith('.png')]
            sources = [attrs for tag, attrs in page.tags if tag == 'source']
            self.assertEqual(len(images), 8)
            self.assertEqual(len(sources), len(images))
            for i, (image, source) in enumerate(zip(images, sources), start=1):
                original = ROOT / name.parent / image['src']
                self.assertTrue(original.is_file())
                self.assertTrue(original.name.startswith(f'{i:02}_'))
                self.assertTrue(image.get('alt', '').strip())
                self.assertEqual((image.get('width'), image.get('height')), ('1206', '2622'))
                header = original.read_bytes()[:24]
                self.assertEqual(header[:8], b'\x89PNG\r\n\x1a\n')
                self.assertEqual(struct.unpack('>II', header[16:24]), (1206, 2622))
                self.assertEqual(source.get('type'), 'image/webp')
                optimized = ROOT / name.parent / source['srcset']
                self.assertTrue(optimized.is_file())
                self.assertEqual(optimized.with_suffix('.png'), original)
                optimized_header = optimized.read_bytes()[:12]
                self.assertEqual(optimized_header[:4], b'RIFF')
                self.assertEqual(optimized_header[8:12], b'WEBP')
                if i == 1:
                    self.assertEqual(image.get('fetchpriority'), 'high')
                    self.assertNotEqual(image.get('loading'), 'lazy')
                else:
                    self.assertEqual(image.get('loading'), 'lazy')

    def test_project_site_http_paths(self):
        class Handler(http.server.SimpleHTTPRequestHandler):
            def do_GET(self):
                parsed = urllib.parse.urlsplit(self.path)
                if not parsed.path.startswith(PREFIX + '/'):
                    self.send_error(404)
                    return
                self.path = parsed.path[len(PREFIX):]
                super().do_GET()

            def log_message(self, *args):
                pass

        server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Handler, directory=str(ROOT)))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            for route, marker in [('/', '推しキャンバス'), ('/privacy/', 'プライバシーポリシー'),
                                  ('/support/', '困ったときは'), ('/guide/', '推しキャンバスの使い方'), ('/en/', 'Your favorites'),
                                  ('/en/guide/', 'How to use OshiCanvas'),
                                  ('/en/privacy/', 'Privacy Policy'), ('/en/support/', 'Help with OshiCanvas'),
                                  ('/styles.css', 'overflow-wrap')]:
                with urllib.request.urlopen(f'http://127.0.0.1:{server.server_port}{PREFIX}{route}', timeout=5) as response:
                    self.assertEqual(response.status, 200)
                    self.assertIn(marker, response.read().decode('utf-8'))
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)


if __name__ == '__main__':
    unittest.main(verbosity=2)
