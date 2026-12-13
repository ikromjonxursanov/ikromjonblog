from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import ArticleForm, CommentForm
from .mixins import AuthorRequiredMixin
from .models import Article


class ArticleListView(ListView):
    model = Article
    template_name = "article/article_list.html"
    context_object_name = "articles"
    paginate_by = 6

    def get_queryset(self):
        queryset = Article.published.select_related("author")
        query = self.request.GET.get("q", "").strip()
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) | Q(summary__icontains=query)
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["query"] = self.request.GET.get("q", "").strip()
        return context


class ArticleDetailView(DetailView):
    model = Article
    template_name = "article/article_detail.html"

    def get_queryset(self):
        """Qoralamani faqat muallifining o'zi va xodimlar ko'ra oladi."""
        queryset = Article.objects.select_related("author").prefetch_related(
            "comments__author"
        )
        user = self.request.user
        if user.is_authenticated and user.is_staff:
            return queryset
        published = Q(status=Article.Status.PUBLISHED)
        if user.is_authenticated:
            return queryset.filter(published | Q(author=user))
        return queryset.filter(published)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["comment_form"] = CommentForm()
        return context


class ArticleCreateView(LoginRequiredMixin, CreateView):
    model = Article
    form_class = ArticleForm
    template_name = "article/article_form.html"

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, "Maqola saqlandi.")
        return super().form_valid(form)


class ArticleUpdateView(AuthorRequiredMixin, UpdateView):
    model = Article
    form_class = ArticleForm
    template_name = "article/article_form.html"

    def form_valid(self, form):
        messages.success(self.request, "Maqola yangilandi.")
        return super().form_valid(form)


class ArticleDeleteView(AuthorRequiredMixin, DeleteView):
    model = Article
    template_name = "article/article_confirm_delete.html"
    success_url = reverse_lazy("article_list")

    def form_valid(self, form):
        messages.success(self.request, "Maqola o'chirildi.")
        return super().form_valid(form)


class CommentCreateView(LoginRequiredMixin, CreateView):
    form_class = CommentForm
    http_method_names = ["post"]

    def form_valid(self, form):
        form.instance.author = self.request.user
        form.instance.article = get_object_or_404(
            Article.published, pk=self.kwargs["pk"]
        )
        messages.success(self.request, "Izohingiz qo'shildi.")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Izoh bo'sh bo'lishi mumkin emas.")
        article = get_object_or_404(Article.published, pk=self.kwargs["pk"])
        return redirect(article)
