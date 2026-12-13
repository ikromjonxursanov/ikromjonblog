from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Article, Comment
from .rendering import render_markdown

User = get_user_model()


class ArticleModelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user(username="muallif", password="parol12345")

    def test_str_is_title(self):
        article = Article.objects.create(
            title="Django asoslari", body="Matn", author=self.author
        )
        self.assertEqual(str(article), "Django asoslari")

    def test_summary_is_generated_from_body(self):
        article = Article.objects.create(
            title="Sarlavha", body="**Qalin** matn", author=self.author, summary=""
        )
        self.assertEqual(article.summary, "Qalin matn")

    def test_summary_is_not_overwritten(self):
        article = Article.objects.create(
            title="Sarlavha", body="Matn", author=self.author, summary="Qo'lda yozilgan"
        )
        self.assertEqual(article.summary, "Qo'lda yozilgan")

    def test_published_manager_hides_drafts(self):
        Article.objects.create(
            title="Qoralama",
            body="Matn",
            author=self.author,
            status=Article.Status.DRAFT,
        )
        published = Article.objects.create(
            title="E'lon", body="Matn", author=self.author
        )
        self.assertEqual(list(Article.published.all()), [published])
        self.assertEqual(Article.objects.count(), 2)

    def test_ordering_is_newest_first(self):
        birinchi = Article.objects.create(title="Birinchi", body="a", author=self.author)
        ikkinchi = Article.objects.create(title="Ikkinchi", body="b", author=self.author)
        self.assertEqual(list(Article.objects.all()), [ikkinchi, birinchi])


class MarkdownRenderingTests(TestCase):
    def test_basic_markdown_is_converted(self):
        self.assertIn("<strong>salom</strong>", render_markdown("**salom**"))

    def test_script_tag_is_stripped(self):
        html = render_markdown("<script>alert('xss')</script>Matn")
        self.assertNotIn("<script>", html)
        self.assertIn("Matn", html)

    def test_event_handler_attribute_is_stripped(self):
        html = render_markdown('<img src="x.png" onerror="alert(1)">')
        self.assertNotIn("onerror", html)

    def test_javascript_protocol_link_is_stripped(self):
        html = render_markdown("[bosing](javascript:alert(1))")
        self.assertNotIn("javascript:", html)


class ArticleListViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user(username="muallif", password="parol12345")
        for i in range(8):
            Article.objects.create(
                title=f"Maqola {i}", summary=f"Qisqacha {i}", body="Matn", author=cls.author
            )
        Article.objects.create(
            title="Qoralama",
            body="Matn",
            author=cls.author,
            status=Article.Status.DRAFT,
        )

    def test_list_is_paginated(self):
        response = self.client.get(reverse("article_list"))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["is_paginated"])
        self.assertEqual(len(response.context["articles"]), 6)

    def test_drafts_are_hidden(self):
        response = self.client.get(reverse("article_list"))
        self.assertNotContains(response, "Qoralama")

    def test_search_filters_by_title(self):
        response = self.client.get(reverse("article_list"), {"q": "Maqola 3"})
        self.assertEqual(response.context["page_obj"].paginator.count, 1)


class ArticleDetailViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user(username="muallif", password="parol12345")
        cls.boshqa = User.objects.create_user(username="boshqa", password="parol12345")
        cls.article = Article.objects.create(
            title="E'lon qilingan", body="Matn", author=cls.author
        )
        cls.draft = Article.objects.create(
            title="Qoralama",
            body="Matn",
            author=cls.author,
            status=Article.Status.DRAFT,
        )

    def test_published_article_is_public(self):
        response = self.client.get(self.article.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "article/article_detail.html")

    def test_draft_is_hidden_from_anonymous_users(self):
        response = self.client.get(self.draft.get_absolute_url())
        self.assertEqual(response.status_code, 404)

    def test_draft_is_hidden_from_other_users(self):
        self.client.login(username="boshqa", password="parol12345")
        response = self.client.get(self.draft.get_absolute_url())
        self.assertEqual(response.status_code, 404)

    def test_draft_is_visible_to_its_author(self):
        self.client.login(username="muallif", password="parol12345")
        response = self.client.get(self.draft.get_absolute_url())
        self.assertEqual(response.status_code, 200)


class ArticlePermissionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user(username="muallif", password="parol12345")
        cls.boshqa = User.objects.create_user(username="boshqa", password="parol12345")
        cls.article = Article.objects.create(
            title="Maqola", body="Matn", author=cls.author
        )

    def test_anonymous_user_is_redirected_to_login(self):
        response = self.client.get(reverse("article_new"))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('article_new')}")

    def test_author_is_set_from_request_user(self):
        self.client.login(username="muallif", password="parol12345")
        response = self.client.post(
            reverse("article_new"),
            {"title": "Yangi", "summary": "", "body": "Matn", "status": "published"},
        )
        yangi = Article.objects.get(title="Yangi")
        self.assertRedirects(response, yangi.get_absolute_url())
        self.assertEqual(yangi.author, self.author)

    def test_other_user_cannot_edit(self):
        self.client.login(username="boshqa", password="parol12345")
        response = self.client.get(reverse("article_edit", args=[self.article.pk]))
        self.assertEqual(response.status_code, 403)

    def test_other_user_cannot_delete(self):
        self.client.login(username="boshqa", password="parol12345")
        response = self.client.post(reverse("article_delete", args=[self.article.pk]))
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Article.objects.filter(pk=self.article.pk).exists())

    def test_author_can_delete(self):
        self.client.login(username="muallif", password="parol12345")
        response = self.client.post(reverse("article_delete", args=[self.article.pk]))
        self.assertRedirects(response, reverse("article_list"))
        self.assertFalse(Article.objects.filter(pk=self.article.pk).exists())


class CommentTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user(username="muallif", password="parol12345")
        cls.article = Article.objects.create(
            title="Maqola", body="Matn", author=cls.author
        )

    def test_anonymous_user_cannot_comment(self):
        response = self.client.post(
            reverse("comment_new", args=[self.article.pk]), {"body": "Izoh"}
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Comment.objects.count(), 0)

    def test_logged_in_user_can_comment(self):
        self.client.login(username="muallif", password="parol12345")
        response = self.client.post(
            reverse("comment_new", args=[self.article.pk]), {"body": "Yaxshi maqola"}
        )
        self.assertRedirects(response, self.article.get_absolute_url())

        comment = Comment.objects.get()
        self.assertEqual(comment.body, "Yaxshi maqola")
        self.assertEqual(comment.author, self.author)
        self.assertEqual(comment.article, self.article)

    def test_empty_comment_is_rejected(self):
        self.client.login(username="muallif", password="parol12345")
        response = self.client.post(
            reverse("comment_new", args=[self.article.pk]), {"body": ""}
        )
        self.assertRedirects(response, self.article.get_absolute_url())
        self.assertEqual(Comment.objects.count(), 0)


class QueryCountTests(TestCase):
    """select_related/prefetch_related olib tashlansa, bu testlar yiqiladi."""

    @classmethod
    def setUpTestData(cls):
        author = User.objects.create_user(username="muallif", password="parol12345")
        articles = [
            Article.objects.create(title=f"Maqola {i}", body="Matn", author=author)
            for i in range(8)
        ]
        cls.article = articles[0]
        for i in range(5):
            Comment.objects.create(
                article=cls.article,
                author=User.objects.create_user(username=f"izohchi{i}", password="parol12345"),
                body=f"Izoh {i}",
            )

    def test_list_query_count_does_not_grow_with_articles(self):
        # 1) sahifalash uchun COUNT, 2) muallif bilan birga maqolalar
        with self.assertNumQueries(2):
            self.client.get(reverse("article_list"))

    def test_detail_query_count_does_not_grow_with_comments(self):
        # 1) maqola + muallif, 2) izohlar, 3) izoh mualliflari
        with self.assertNumQueries(3):
            self.client.get(self.article.get_absolute_url())
