#!/usr/bin/env python3
"""Build the bilingual benchmark post from its supplied Markdown sources.

Run from any directory. --check verifies generated files without writing them.
The published site serves the generated HTML directly; it needs no runtime build.
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from bs4 import BeautifulSoup
from markdown_it import MarkdownIt
import yaml

ROOT = Path(__file__).resolve().parents[1]
SLUG = 'building-trusted-ai-benchmarks'
POST = ROOT / 'blog' / SLUG
ASSETS = ROOT / 'images' / 'blog' / SLUG
URL = f'/blog/{SLUG}/'
PUBLISHED = '2026-11-29'
MD = MarkdownIt('commonmark', {'html': False}).enable('table')


def quoted_cjk_strong(state, silent):
    """Honor the supplied **「Chinese quote」** markup beside CJK text.

    CommonMark's punctuation delimiter rules otherwise leave these stars visible.
    Keep the source text unchanged and emit the intended semantic strong element.
    """
    if not state.src.startswith('**「', state.pos):
        return False
    end = state.src.find('」**', state.pos + 3)
    if end < 0 or end + 3 > state.posMax:
        return False
    content = state.src[state.pos + 2:end + 1]
    if '\n' in content:
        return False
    if not silent:
        state.push('strong_open', 'strong', 1)
        state.push('text', '', 0).content = content
        state.push('strong_close', 'strong', -1)
    state.pos = end + 3
    return True


MD.inline.ruler.before('emphasis', 'quoted_cjk_strong', quoted_cjk_strong)


def read_source(language):
    source = (POST / 'content' / f'{language}.md').read_text(encoding='utf-8')
    match = re.match(r'\A---\r?\n(.*?)\r?\n---\r?\n(.*)\Z', source, re.S)
    if not match:
        raise ValueError(f'{language}: missing front matter')
    metadata = yaml.safe_load(match[1])
    if metadata.get('slug') != SLUG or metadata.get('lang') != language:
        raise ValueError(f'{language}: unexpected slug/language')
    for field in ['title', 'subtitle']:
        if not isinstance(metadata.get(field), str) or not metadata[field].strip():
            raise ValueError(f'{language}: missing {field}')
    return metadata, match[2]


def render_body(language, body):
    soup = BeautifulSoup(MD.render(body), 'html.parser')
    references = set()
    for image in soup.select('img'):
        match = re.fullmatch(r'\./assets/([a-z0-9-]+\.svg)', image['src'])
        if not match or not match[1].endswith(f'-{language}.svg'):
            raise ValueError(f'{language}: invalid figure path {image["src"]}')
        filename = match[1]
        references.add(filename)
        figure_path = ASSETS / filename
        svg = ET.parse(figure_path).getroot()
        box = [float(value) for value in svg.attrib['viewBox'].split()]
        if len(box) != 4 or min(box[2:]) <= 0:
            raise ValueError(f'Invalid SVG viewBox: {filename}')
        image['src'] = f'/images/blog/{SLUG}/{filename}'
        image['width'], image['height'] = str(int(box[2])), str(int(box[3]))
        # All 12 SVGs total under 80 KB; load both languages for immediate switching.
        image['loading'], image['decoding'] = 'eager', 'async'
        open_text = '查看原图 ↗' if language == 'zh' else 'Open figure ↗'
        figure = soup.new_tag('figure', attrs={'class': 'article-figure'})
        link = soup.new_tag('a', href=image['src'], target='_blank', rel='noopener')
        link['aria-label'] = f'{image.get("alt", "")} — {open_text}'
        parent = image.parent
        if parent.name != 'p' or len(parent.find_all(recursive=False)) != 1:
            raise ValueError('Expected a standalone Markdown figure')
        parent.replace_with(figure)
        link.append(image.extract())
        figure.append(link)
        caption = soup.new_tag('figcaption')
        caption.append(image.get('alt', ''))
        caption.append(' · ')
        open_link = soup.new_tag('a', href=image['src'], target='_blank', rel='noopener')
        open_link.string = open_text
        caption.append(open_link)
        figure.append(caption)
    expected = {path.name for path in ASSETS.glob(f'*-{language}.svg')}
    if len(expected) != 6 or references != expected:
        raise ValueError(f'{language}: figure references do not match the six supplied SVGs')
    for table in soup.select('table'):
        label = 'Benchmark 生命周期对比表，可横向滚动' if language == 'zh' else 'Benchmark lifecycle comparison; scroll horizontally'
        wrapper = soup.new_tag('div', attrs={
            'class': 'table-scroll', 'role': 'region', 'tabindex': '0', 'aria-label': label,
        })
        table.wrap(wrapper)
        for heading in table.select('thead th'):
            heading['scope'] = 'col'
        for row in table.select('tbody tr'):
            first = row.find('td')
            first.name, first['scope'] = 'th', 'row'
    for number, heading in enumerate(soup.select('h2'), 1):
        heading['id'] = f'{language}-section-{number}'
    if len(soup.select('table')) != 1 or len(soup.select('h2')) != 6:
        raise ValueError(f'{language}: missing comparison table or article sections')
    if len(soup.select('ul')) != 2 or len(soup.select('ol')) != 1:
        raise ValueError(f'{language}: Markdown lists did not render correctly')
    return str(soup)


def section(language, metadata, body):
    hidden = ' hidden' if language == 'en' else ''
    lang_tag = 'zh-CN' if language == 'zh' else 'en'
    date = '2026年11月29日' if language == 'zh' else 'Nov 29, 2026'
    title, subtitle = html.escape(metadata['title']), html.escape(metadata['subtitle'])
    return f'''      <section id="article-{language}" lang="{lang_tag}" data-article-language="{language}" data-title="{title}" data-description="{subtitle}"{hidden}>
        <header class="blog-post-header">
          <time class="blog-date" datetime="{PUBLISHED}">{date}</time>
          <h1>{title}</h1>
          <p class="blog-post-subtitle">{subtitle}</p>
          <p class="blog-post-byline">Jie Huang</p>
        </header>
        <div class="blog-prose">
{render_body(language, body)}
        </div>
      </section>'''


def build_page(sources):
    zh = sources['zh'][0]
    home = BeautifulSoup((ROOT / 'index.html').read_text(encoding='utf-8'), 'html.parser')
    header = home.select_one('.site-header')
    for link in header.select('a[href^="#"]'):
        link['href'] = '/' if link['href'] == '#top' else '/' + link['href']
    panels = '\n'.join(section(language, *sources[language]) for language in ['zh', 'en'])
    return f'''<!doctype html>
<!-- Generated by scripts/build_benchmark_blog.py; edit content/zh.md and content/en.md. -->
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(zh['title'])} | Jie Huang</title>
  <meta name="description" content="{html.escape(zh['subtitle'])}">
  <link rel="canonical" href="https://jie-1203.github.io{URL}">
  <link rel="alternate" hreflang="zh-CN" href="https://jie-1203.github.io{URL}?lang=zh">
  <link rel="alternate" hreflang="en" href="https://jie-1203.github.io{URL}?lang=en">
  <link rel="alternate" hreflang="x-default" href="https://jie-1203.github.io{URL}">
  <link rel="icon" type="image/png" sizes="32x32" href="/images/favicon-32x32.png?v=20260521">
  <script src="/assets/js/theme.js"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Lato:wght@300;400;700&family=Merriweather:ital,wght@0,300;0,700;1,300&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
  <link rel="stylesheet" href="/assets/css/site.css">
  <link rel="stylesheet" href="/assets/css/blog.css">
  <link rel="stylesheet" href="/assets/css/bilingual-article.css">
  <script src="/assets/js/navigation.js" defer></script>
  <script src="/assets/js/bilingual-article.js" defer></script>
</head>
<body>
  {header}
  <main class="container blog-post-container bilingual-article">
    <div class="blog-post-toolbar">
      <nav class="blog-nav" aria-label="Breadcrumb"><a href="/">Jie Huang</a> &nbsp;/&nbsp; <a href="/blog/">Blog</a></nav>
      <div data-language-switcher role="group" aria-label="文章语言" hidden>
        <button type="button" data-language="zh" aria-pressed="true" lang="zh-CN">中文</button>
        <button type="button" data-language="en" aria-pressed="false" lang="en">EN</button>
      </div>
    </div>
    <article id="article" data-current-language="zh" data-post-title-suffix=" | Jie Huang">
{panels}
    </article>
    <p data-language-status role="status" aria-live="polite" aria-atomic="true"></p>
    <p class="blog-post-back"><a href="/blog/" data-article-back>← 返回 Blog</a></p>
    <footer class="site-footer"><p><a href="/">Jie Huang</a> &middot; Blog</p></footer>
  </main>
</body>
</html>
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verify generated output is up to date')
    args = parser.parse_args()
    sources = {language: read_source(language) for language in ['zh', 'en']}
    page = build_page(sources)
    entries_path = ROOT / 'data/blog-posts.json'
    entries = json.loads(entries_path.read_text(encoding='utf-8'))
    entry = {
        'title': sources['zh'][0]['title'], 'date': PUBLISHED, 'lang': 'zh-CN', 'url': URL,
        'image': f'/images/blog/{SLUG}/lifecycle-zh.svg',
        'imageAlt': 'Benchmark 全生命周期：七大阶段与双闭环',
        'imageFit': 'contain', 'excerpt': sources['zh'][0]['subtitle'],
    }
    entries = [entry] + [item for item in entries if item['url'] != URL]
    outputs = {POST / 'index.html': page, entries_path: json.dumps(entries, ensure_ascii=False, indent=2) + '\n'}
    for path, content in outputs.items():
        if args.check:
            if not path.exists() or path.read_text(encoding='utf-8') != content:
                raise SystemExit(f'Out-of-date generated file: {path.relative_to(ROOT)}')
        else:
            path.write_text(content, encoding='utf-8')
    print(('Checked' if args.check else 'Built') + ': bilingual article, 12 SVG references, 2 tables, 6 lists, and blog listing.')


if __name__ == '__main__':
    main()
