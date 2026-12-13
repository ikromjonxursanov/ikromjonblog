"""Maqola matnini Markdown'dan xavfsiz HTML'ga aylantirish.

Matnni foydalanuvchi kiritadi va shablonda HTML sifatida chiqaramiz,
shuning uchun render natijasini bleach bilan tozalaymiz: ruxsat etilmagan
teg va atributlar (`<script>`, `onclick=` va hokazo) olib tashlanadi.
"""

import bleach
import markdown

MARKDOWN_EXTENSIONS = ["fenced_code", "tables", "nl2br"]

ALLOWED_TAGS = [
    "p", "br", "hr",
    "h1", "h2", "h3", "h4", "h5", "h6",
    "strong", "em", "del", "sup", "sub",
    "ul", "ol", "li",
    "blockquote", "pre", "code",
    "a", "img",
    "table", "thead", "tbody", "tr", "th", "td",
]

ALLOWED_ATTRIBUTES = {
    "a": ["href", "title"],
    "img": ["src", "alt", "title"],
    "code": ["class"],
    "pre": ["class"],
}

ALLOWED_PROTOCOLS = ["http", "https", "mailto"]


def render_markdown(text: str) -> str:
    html = markdown.markdown(text or "", extensions=MARKDOWN_EXTENSIONS)
    return bleach.clean(
        html,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        protocols=ALLOWED_PROTOCOLS,
        strip=True,
    )
