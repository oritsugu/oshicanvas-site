"""Fill in the v1.2.0 public release date, or check that it was filled in.

The v1.2 pages are prepared before the App Store release, with placeholders where the release date goes.
After the general release is confirmed (Apple Lookup, Japan and US), run:

    python tools/release_date.py --date 2026-12-20

Before publishing, `python tools/release_date.py --check` must pass (no placeholder left).
"""
import argparse
import datetime
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
PAGES = ['index.html', 'en/index.html', 'support/index.html', 'en/support/index.html',
         'guide/index.html', 'en/guide/index.html']
TOKENS = ('__V12_RELEASE_DATE_ISO__', '__V12_RELEASE_DATE_JA__', '__V12_RELEASE_DATE_EN__')


def remaining():
    return [(page, token) for page in PAGES for token in TOKENS if token in (ROOT / page).read_text('utf-8')]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--date', type=datetime.date.fromisoformat, help='Public release date (YYYY-MM-DD, JST)')
    group.add_argument('--check', action='store_true', help='Fail if a release-date placeholder is left')
    args = parser.parse_args()
    if args.check:
        left = remaining()
        if left:
            parser.exit(1, 'Release date not filled in: ' + ', '.join(f'{p} ({t})' for p, t in left) + '\n')
        print('Release date filled in on all pages')
        return
    day = args.date
    values = {
        '__V12_RELEASE_DATE_ISO__': day.isoformat(),
        '__V12_RELEASE_DATE_JA__': f'{day.year}年{day.month}月{day.day}日',
        '__V12_RELEASE_DATE_EN__': f'{day:%B} {day.day}, {day.year}',
    }
    changed = 0
    for page in PAGES:
        path = ROOT / page
        text = path.read_text('utf-8')
        new = text
        for token, value in values.items():
            new = new.replace(token, value)
        if new != text:
            path.write_text(new, encoding='utf-8', newline='\n')
            changed += 1
    print(f'Filled in {day.isoformat()} on {changed} pages')


if __name__ == '__main__':
    main()
