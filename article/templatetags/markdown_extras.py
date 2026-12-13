from django import template
from django.utils.safestring import mark_safe

from article.rendering import render_markdown

register = template.Library()


@register.filter
def markdownify(value):
    """Maqola matnini Markdown'dan tozalangan HTML'ga aylantiradi."""
    return mark_safe(render_markdown(value))
