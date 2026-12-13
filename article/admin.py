from django.contrib import admin

from .models import Article, Comment


class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0
    fields = ("author", "body", "created_at")
    readonly_fields = ("created_at",)


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("title", "summary")
    date_hierarchy = "created_at"
    autocomplete_fields = ("author",)
    readonly_fields = ("created_at", "updated_at")
    inlines = (CommentInline,)

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("author")


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("body", "author", "article", "created_at")
    list_filter = ("created_at",)
    search_fields = ("body",)
    autocomplete_fields = ("author", "article")

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("author", "article")
