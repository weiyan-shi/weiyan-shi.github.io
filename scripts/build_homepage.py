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

    zh_title = '石唯妍 (Weiyan Shi) | 人机交互研究员'
    zh_description = '石唯妍（Weiyan Shi），新加坡科技设计大学（SUTD）人机交互方向博士候选人，探索 AI 如何学习并放大人类专家的专业能力，并在协作中成为更得力的伙伴。'
    zh_json_ld = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": "https://weiyan-shi.github.io/#website",
                "url": "https://weiyan-shi.github.io/zh.html",
                "inLanguage": "zh-Hans",
                "name": "石唯妍 (Weiyan Shi)",
                "alternateName": ["石唯妍", "Weiyan Shi"],
                "publisher": {"@id": "https://weiyan-shi.github.io/#person"}
            },
            {
                "@type": "Person",
                "@id": "https://weiyan-shi.github.io/#person",
                "name": "石唯妍",
                "alternateName": ["Weiyan Shi", "missckroach"],
                "url": "https://weiyan-shi.github.io/zh.html",
                "image": "https://weiyan-shi.github.io/images/weiyan/weiyan-profile-20261026.jpg",
                "jobTitle": "人机交互博士候选人",
                "affiliation": {
                    "@type": "CollegeOrUniversity",
                    "name": "新加坡科技设计大学（SUTD）",
                    "alternateName": "Singapore University of Technology and Design",
                    "url": "https://www.sutd.edu.sg/"
                },
                "knowsAbout": [
                    "人机交互",
                    "人智交互",
                    "多模态大模型",
                    "Human–computer interaction",
                    "Human–AI interaction",
                    "Multimodal AI"
                ],
                "sameAs": [
                    "https://x.com/missckroach",
                    "https://www.linkedin.com/in/shiweiyan",
                    "https://orcid.org/0009-0001-6035-9678",
                    "https://scholar.google.com/citations?user=ywi8b0EAAAAJ&hl=en",
                    "https://www.xiaohongshu.com/user/profile/59d1ff8820e88f5d269026f7"
                ]
            }
        ]
    }, ensure_ascii=False, indent=2)

    chinese = re.sub(r'<!-- component: ([a-z]+) -->', chinese_component, template)
    chinese = chinese.replace('<html lang="en">', '<html lang="zh-Hans">')
    chinese = chinese.replace('<span data-nosnippet>/ 石唯妍</span>', '<span>/ 石唯妍</span>')
    chinese = chinese.replace('<span class="site-name">Weiyan Shi</span>', '<span class="site-name">石唯妍</span>')
    chinese = chinese.replace('Weiyan Shi | Human–AI Interaction Researcher', zh_title)
    chinese = chinese.replace('content="Weiyan Shi"', 'content="石唯妍 (Weiyan Shi)"')
    chinese = chinese.replace('alt="Weiyan Shi"', 'alt="石唯妍 (Weiyan Shi)"')
    chinese = chinese.replace('Weiyan Shi is a human–AI interaction researcher exploring how AI can learn from and scale up human expertise.', zh_description)
    chinese = chinese.replace('rel="canonical" href="https://weiyan-shi.github.io/"', 'rel="canonical" href="https://weiyan-shi.github.io/zh.html"')
    chinese = chinese.replace('property="og:url" content="https://weiyan-shi.github.io/"', 'property="og:url" content="https://weiyan-shi.github.io/zh.html"')
    chinese = chinese.replace('content="en_US"', 'content="zh_CN"')
    chinese = re.sub(
        r'<script type="application/ld\+json">.*?</script>',
        f'<script type="application/ld+json">\n{zh_json_ld}\n    </script>',
        chinese,
        flags=re.S,
    )
    chinese = chinese.replace('最近更新： <span id="last-updated"></span>', f'最近更新：<span id="last-updated">{today.year} 年 {today.month} 月</span>')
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
