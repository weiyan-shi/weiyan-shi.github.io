#!/usr/bin/env python3
"""Render the homepage before publishing so content does not require JavaScript."""
from datetime import date
from pathlib import Path
import re
import json
from html import escape, unescape

ROOT = Path(__file__).resolve().parents[1]
I18N_BLOCK = re.compile(r'<!-- i18n: ([\w.-]+) -->(.*?)<!-- /i18n: \1 -->', re.S)


def build():
    template = (ROOT / "_templates/homepage.html").read_text()
    today = date.today()
    locale = json.loads((ROOT / 'locales/zh.json').read_text())

    def translate_text(match):
        original = match[1]
        key = ' '.join(unescape(original).split())
        translated = locale['text'].get(key)
        if translated is None and ' - Present' in key:
            translated = key.replace(' - Present', ' — 至今')
        if translated is None:
            return match[0]
        leading = re.match(r'\s*', original)[0]
        trailing = re.search(r'\s*$', original)[0]
        return '>' + leading + escape(translated) + trailing + '<'

    def render_component(name, chinese=False):
        source = (ROOT / 'components' / f'{name}.html').read_text()
        # Complete prose blocks keep translated word order and punctuation together.
        # The surrounding component, dates, layout classes and icons are shared.
        source = I18N_BLOCK.sub(
            lambda block: locale['html'][block[1]] if chinese else block[2], source)
        if '<!-- i18n:' in source or '<!-- /i18n:' in source:
            raise ValueError(f'Unmatched translation block in {name}')
        if chinese:
            source = re.sub(r'>([^<>]+)<', translate_text, source)
        return source.strip()

    def component(match):
        return render_component(match[1])

    page = re.sub(r"<!-- component: ([a-z]+) -->", component, template)
    page = page.replace('<span id="last-updated"></span>',
                        f'<span id="last-updated">{today:%B %Y}.</span>')
    languages = '<span class="language-switch" aria-label="Language"><a href="index.html" lang="en" aria-current="page">EN</a><span aria-hidden="true">/</span><a href="zh.html" lang="zh-Hans">中文</a></span>'
    page = page.replace('</nav>', languages + '</nav>')
    (ROOT / "index.html").write_text(page)
    def chinese_component(match):
        return render_component(match[1], chinese=True)

    chinese = re.sub(r'<!-- component: ([a-z]+) -->', chinese_component, template)
    chinese = chinese.replace('<html lang="en">', '<html lang="zh-Hans">')
    chinese = chinese.replace('<span class="site-name">Weiyan Shi</span>', '<span class="site-name">石唯妍</span>')
    chinese = chinese.replace('Weiyan Shi | Human–AI Interaction Researcher', 'Weiyan Shi | 人机交互研究者')
    chinese = chinese.replace('Weiyan Shi is a human–AI interaction researcher exploring how AI can learn from and scale up human expertise.', 'Weiyan Shi 是一名人机交互研究者，探索 AI 如何学习并规模化运用人类的专业知识。')
    chinese = chinese.replace('rel="canonical" href="https://weiyan-shi.github.io/"', 'rel="canonical" href="https://weiyan-shi.github.io/zh.html"')
    chinese = chinese.replace('property="og:url" content="https://weiyan-shi.github.io/"', 'property="og:url" content="https://weiyan-shi.github.io/zh.html"')
    chinese = chinese.replace('content="en_US"', 'content="zh_CN"')
    chinese = chinese.replace('<span id="last-updated"></span>', f'<span id="last-updated">{today.year} 年 {today.month} 月</span>')
    chinese = chinese.replace('</nav>', languages.replace(' lang="en" aria-current="page"', ' lang="en"').replace('lang="zh-Hans"', 'lang="zh-Hans" aria-current="page"') + '</nav>')
    (ROOT / 'zh.html').write_text(chinese)
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        '  <url><loc>https://weiyan-shi.github.io/</loc>'
        f'<lastmod>{today.isoformat()}</lastmod></url>\n'
        '  <url><loc>https://weiyan-shi.github.io/zh.html</loc>'
        f'<lastmod>{today.isoformat()}</lastmod></url>\n'
        '</urlset>\n'
    )


if __name__ == "__main__":
    build()
