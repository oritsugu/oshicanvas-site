"""Render shared static markup. GitHub Pages needs no runtime or build step, and the site ships no JavaScript.

Generated regions (edit the sources, then run this script; `--check` fails when a page is stale):
* `<!-- shared:header -->` / `<!-- shared:footer -->`: navigation, plus the back-to-top link after the footer.
* `<!-- shared:toc -->`: the collapsible table of contents for narrow screens, copied from the page's
  `<nav class="contents">` (the side table of contents on wide screens), so both always list the same sections.
* `<!-- shots:KEY -->` (guide pages): operation screenshots from tools/guide_shots.json, with a CSS-only
  enlarged view. Entries whose image files are missing for a language are skipped.
* `/* generated:toc-spy */` in styles.css: scroll-driven highlighting of the section being read.
"""
import argparse
import html
import json
import pathlib
import re
import struct

ROOT = pathlib.Path(__file__).resolve().parents[1]
PAGES = [(lang, kind) for lang in ('ja', 'en') for kind in ('home', 'guide', 'support', 'privacy')]
TOC_KINDS = ('guide', 'support', 'privacy')
STORE = 'https://apps.apple.com/app/id6830176906'
SHOTS = ROOT / 'tools' / 'guide_shots.json'
COPY = {
    'ja': {
        'brand': '推しキャンバス', 'tagline': 'OshiCanvas', 'home': 'ホーム',
        'features': '機能紹介', 'guide': '使い方', 'pro': 'Free / Pro', 'local': 'データ保存',
        'support': 'サポート', 'privacy': 'プライバシー', 'language': 'English',
        'menu': 'メニュー', 'nav': 'メインナビゲーション', 'footer': 'フッター',
        'store': 'App Storeでダウンロード', 'message': '推し活の記録を、自分らしく。',
        'top': 'ページの先頭へ戻る', 'contents': '目次', 'enlarge': '（拡大して表示）', 'close': '閉じる',
        'oritsugu': 'ORITSUGU', 'oritsugu_site': 'ORITSUGU公式サイト',
        'oritsugu_tagline': '大切な体験を、未来へ。',
        'oritsugu_product': '推しキャンバスは、ORITSUGUが開発するアプリです。',
    },
    'en': {
        'brand': 'OshiCanvas', 'tagline': 'YOUR FAVORITES, YOUR WAY', 'home': 'Home',
        'features': 'Features', 'guide': 'Guide', 'pro': 'Free / Pro', 'local': 'Local storage',
        'support': 'Support', 'privacy': 'Privacy', 'language': '日本語',
        'menu': 'Menu', 'nav': 'Main navigation', 'footer': 'Footer',
        'store': 'Download on the App Store', 'message': 'Keep the things you love, your way.',
        'top': 'Back to top', 'contents': 'Contents', 'enlarge': ' (enlarge)', 'close': 'Close',
        'oritsugu': 'ORITSUGU', 'oritsugu_site': 'ORITSUGU official website',
        'oritsugu_tagline': 'Meaningful moments. Made to last.',
        'oritsugu_product': 'OshiCanvas is an app developed by ORITSUGU.',
    },
}


def page_path(lang, kind):
    return pathlib.Path('en' if lang == 'en' else '') / ('' if kind == 'home' else kind) / 'index.html'


def relative_url(source, target):
    import posixpath
    path = posixpath.relpath(target.parent.as_posix(), source.parent.as_posix())
    return './' if path == '.' else path + '/'


def relative_file(source, site_path):
    import posixpath
    return posixpath.relpath(site_path, source.parent.as_posix() or '.')


def links(lang, kind):
    source = page_path(lang, kind)
    home = relative_url(source, page_path(lang, 'home'))
    other = 'en' if lang == 'ja' else 'ja'
    result = []
    for key in ('home', 'features', 'guide', 'pro', 'local', 'support', 'privacy', 'oritsugu', 'language'):
        if key == 'oritsugu':
            url = 'https://oritsugu.com/'
        elif key in ('features', 'pro', 'local'):
            url = home + '#' + key
        elif key == 'language':
            url = relative_url(source, page_path(other, kind))
        else:
            url = relative_url(source, page_path(lang, key))
        attrs = f' lang="{other}" hreflang="{other}"' if key == 'language' else ''
        if key == kind:
            attrs += ' aria-current="page"'
        result.append(f'<a href="{url}"{attrs}>{html.escape(COPY[lang][key])}</a>')
    return '\n'.join(result)


def layout(lang, kind):
    copy = COPY[lang]
    home = relative_url(page_path(lang, kind), page_path(lang, 'home'))
    items = links(lang, kind)
    oritsugu_logo = relative_file(page_path(lang, kind), 'assets/brand/oritsugu-horizontal-white.svg')
    # The back-to-top target is an empty block at the start of the page, not the sticky header: a sticky element
    # scrolls into view where it is currently stuck, so linking to it would not move the page.
    header = f'''<div id="top"></div>
<header class="site-header"><div class="shell header-inner">
  <a class="brand" href="{home}" aria-label="OshiCanvas {copy['home']}"><span class="brand-symbol" aria-hidden="true">✦</span><span><b>{copy['brand']}</b><small>{copy['tagline']}</small></span></a>
  <nav class="site-nav desktop-nav" aria-label="{copy['nav']}">
{items}
  </nav>
  <details class="mobile-menu">
    <summary><span class="menu-icon" aria-hidden="true"></span>{copy['menu']}</summary>
    <nav class="site-nav" aria-label="{copy['nav']}">
{items}
    </nav>
  </details>
</div></header>'''
    footer = f'''<footer class="site-footer"><div class="shell footer-inner">
  <div><b>{copy['brand']}</b><p>{copy['message']}</p><a class="footer-store" href="{STORE}">{copy['store']}</a></div>
  <nav class="footer-links" aria-label="{copy['footer']}">
{items}
  </nav>
  <div class="oritsugu-footer">
    <a class="oritsugu-lockup" href="https://oritsugu.com/" aria-label="{copy['oritsugu_site']}"><img src="{oritsugu_logo}" width="2168" height="512" loading="lazy" alt="ORITSUGU"></a>
    <div><p class="oritsugu-tagline">{copy['oritsugu_tagline']}</p><p>{copy['oritsugu_product']}</p><a class="oritsugu-site-link" href="https://oritsugu.com/">{copy['oritsugu_site']} →</a></div>
  </div>
  <p class="copyright">© 2026 ORITSUGU. All rights reserved.</p>
</div></footer>
<div class="to-top-track"><a class="to-top" href="#top" aria-label="{copy['top']}"><span class="to-top-arrow" aria-hidden="true"></span>TOP</a></div>'''
    return {'header': header, 'footer': footer}


def replace_region(content, start, end, markup, where):
    pattern = re.escape(start) + r'.*?' + re.escape(end)
    content, count = re.subn(pattern, lambda _: start + '\n' + markup + '\n' + end, content, flags=re.S)
    if count != 1:
        raise ValueError(f'{where}: expected one {start} region')
    return content


def toc_fold(content, lang, where):
    side = re.search(r'<nav class="contents" aria-label="([^"]+)">(.*?)</nav>', content, re.S)
    if not side:
        raise ValueError(f'{where}: missing <nav class="contents">')
    ol = re.search(r'<ol>.*?</ol>', side.group(2), re.S).group()
    label = COPY[lang]['contents']
    return (f'<details class="toc-fold"><summary>{label}</summary>'
            f'<nav aria-label="{side.group(1)}">{ol}</nav></details>')


def png_size(path):
    header = path.read_bytes()[:24]
    if header[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError(f'{path} is not a PNG')
    return struct.unpack('>II', header[16:24])


def shots(lang, kind, key, entries):
    """Figures for one guide section. Missing files are skipped: no placeholder frames."""
    copy = COPY[lang]
    source = page_path(lang, kind)
    figures, boxes = [], []
    present = [e for e in entries
               if (ROOT / (e['image'].format(lang=lang) + '.png')).is_file()
               and (ROOT / (e['image'].format(lang=lang) + '.webp')).is_file()]
    for n, entry in enumerate(present, start=1):
        base = entry['image'].format(lang=lang)
        png, webp = relative_file(source, base + '.png'), relative_file(source, base + '.webp')
        width, height = png_size(ROOT / (base + '.png'))
        alt = html.escape(entry['alt'][lang], quote=True)
        caption = html.escape(entry['caption'][lang])
        step = f'<span class="shot-step">{int(entry["step"])}</span>' if entry.get('step') else ''
        shot, zoom = f'shot-{key}-{n}', f'zoom-{key}-{n}'
        figures.append(
            f'<figure class="shot" id="{shot}"><a class="shot-open" href="#{zoom}">'
            f'<picture><source type="image/webp" srcset="{webp}"><img src="{png}" loading="lazy" width="{width}" height="{height}" alt="{alt}"></picture>'
            f'<span class="visually-hidden">{html.escape(copy["enlarge"])}</span></a>'
            f'<figcaption>{step}{caption}</figcaption></figure>')
        boxes.append(
            f'<div class="lightbox" id="{zoom}"><a class="lightbox-backdrop" href="#{shot}" tabindex="-1" aria-hidden="true"></a>'
            f'<picture><source type="image/webp" srcset="{webp}"><img src="{png}" loading="lazy" width="{width}" height="{height}" alt="{alt}"></picture>'
            f'<a class="lightbox-close" href="#{shot}">{html.escape(copy["close"])}</a></div>')
    if not figures:
        return ''
    return f'<div class="shots">{"".join(figures)}</div>\n' + '\n'.join(boxes)


def render(content, lang, kind, shot_data):
    where = f'{lang}/{kind}'
    for name, markup in layout(lang, kind).items():
        content = replace_region(content, f'<!-- shared:{name}:start -->', f'<!-- shared:{name}:end -->', markup, where)
    if kind in TOC_KINDS:
        content = replace_region(content, '<!-- shared:toc:start -->', '<!-- shared:toc:end -->',
                                 toc_fold(content, lang, where), where)
    for key in re.findall(r'<!-- shots:([a-z0-9-]+):start -->', content):
        content = replace_region(content, f'<!-- shots:{key}:start -->', f'<!-- shots:{key}:end -->',
                                 shots(lang, kind, key, shot_data.get(key, [])), where)
    return content


def toc_spy_css(pages):
    """Highlight the side-contents link of the section crossing a line at 35% of the viewport."""
    ids = []
    for content in pages:
        side = re.search(r'<nav class="contents" aria-label="[^"]+">(.*?)</nav>', content, re.S)
        if side:
            ids += [i for i in re.findall(r'href="#([a-z0-9-]+)"', side.group(1)) if i not in ids]
    names = ','.join(f'--toc-{i}' for i in ids)
    spy = '\n'.join(f'#{i}{{view-timeline-name:--toc-{i}}}.has-toc>.contents a[href="#{i}"]{{animation-timeline:--toc-{i}}}' for i in ids)
    fallback = ','.join(f'.has-toc:has(#{i}:target)>.contents a[href="#{i}"]' for i in ids)
    return (f'@supports (animation-timeline:view()){{\n.has-toc{{timeline-scope:{names}}}\n'
            f'.has-toc>section{{view-timeline-inset:35% 64%}}\n'
            f'.has-toc>.contents a{{animation:toc-current linear;animation-fill-mode:none}}\n{spy}\n}}\n'
            f'@supports not (animation-timeline:view()){{\n{fallback}{{color:var(--berry);background:var(--soft);border-left-color:var(--berry)}}\n}}')


def render_css(css, pages):
    start, end = '/* generated:toc-spy:start */', '/* generated:toc-spy:end */'
    return replace_region(css, start, end, toc_spy_css(pages), 'styles.css')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Check generated files without writing')
    args = parser.parse_args()
    shot_data = {k: v for k, v in json.loads(SHOTS.read_text('utf-8')).items() if not k.startswith('_')}
    stale, rendered = [], []
    for lang, kind in PAGES:
        path = ROOT / page_path(lang, kind)
        current = path.read_text('utf-8')
        expected = render(current, lang, kind, shot_data)
        rendered.append(expected)
        if current != expected:
            stale.append(str(path.relative_to(ROOT)))
            if not args.check:
                path.write_text(expected, encoding='utf-8', newline='\n')
    css_path = ROOT / 'styles.css'
    css = css_path.read_text('utf-8')
    expected_css = render_css(css, rendered)
    if css != expected_css:
        stale.append('styles.css')
        if not args.check:
            css_path.write_text(expected_css, encoding='utf-8', newline='\n')
    if args.check and stale:
        parser.exit(1, 'Generated markup needs regeneration: ' + ', '.join(stale) + '\n')
    print(f'Shared navigation: {len(PAGES)} pages up to date' if args.check else f'Updated {len(stale)} files')


if __name__ == '__main__':
    main()
