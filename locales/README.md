# Bilingual homepage

Both pages are built from the same `_templates/homepage.html` and `components/*.html`,
and use the same CSS. Do not add separate Chinese layout components.

- English copy lives in the shared components.
- `zh.json` contains the Chinese translations: `text` for labels and short standalone
  text, and `html` for complete prose blocks that contain links or inline emphasis.
- Wrap complete sentences/paragraphs in `<!-- i18n: unique.key -->` and
  `<!-- /i18n: unique.key -->` comments, then add that key to `html`. Translate the
  full sentence, including punctuation, rather than fragments around a link.
- Dates, award layout, news icons and structural CSS classes stay in the shared
  component outside translated blocks. Preserve link destinations and inline
  emphasis classes inside translated prose.
- Edit both language versions when changing facts. The build fails if a marked
  prose block has no Chinese translation.

Run `python3 scripts/build_homepage.py` to regenerate `index.html`, `zh.html`, and
`sitemap.xml`. Check both languages at desktop and mobile widths before publishing.
