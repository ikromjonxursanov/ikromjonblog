from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.html import strip_tags
from django.utils.text import Truncator

from .rendering import render_markdown


class PublishedArticleManager(models.Manager):
    """Faqat e'lon qilingan maqolalarni qaytaradi."""

    def get_queryset(self):
        return super().get_queryset().filter(status=Article.Status.PUBLISHED)


class Article(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Qoralama"
        PUBLISHED = "published", "E'lon qilingan"

    title = models.CharField("sarlavha", max_length=255)
    summary = models.CharField("qisqacha mazmun", max_length=255, blank=True)
    body = models.TextField("matn", help_text="Markdown formatida yoziladi.")
    photo = models.ImageField("rasm", upload_to="images/%Y/%m/", blank=True)
    status = models.CharField(
        "holati",
        max_length=10,
        choices=Status.choices,
        default=Status.PUBLISHED,
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="articles",
        verbose_name="muallif",
    )
    created_at = models.DateTimeField("yaratilgan sana", auto_now_add=True)
    updated_at = models.DateTimeField("tahrirlangan sana", auto_now=True)

    objects = models.Manager()
    published = PublishedArticleManager()

    class Meta:
        ordering = ("-created_at",)
        indexes = [models.Index(fields=["-created_at"])]
        verbose_name = "maqola"
        verbose_name_plural = "maqolalar"

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.summary:
            plain_text = strip_tags(render_markdown(self.body))
            self.summary = Truncator(plain_text).chars(200)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("article_detail", args=[self.pk])



class Comment(models.Model):
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="maqola",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="muallif",
    )
    body = models.CharField("izoh", max_length=500)
    created_at = models.DateTimeField("sana", auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        verbose_name = "izoh"
        verbose_name_plural = "izohlar"

    def __str__(self):
        return Truncator(self.body).chars(50)

    def get_absolute_url(self):
        return self.article.get_absolute_url()
