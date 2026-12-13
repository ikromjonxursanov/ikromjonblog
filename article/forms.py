from django import forms

from .models import Article, Comment


class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ("title", "summary", "body", "photo", "status")
        widgets = {
            "summary": forms.TextInput(
                attrs={"placeholder": "Bo'sh qoldirilsa, matndan avtomatik olinadi"}
            ),
            "body": forms.Textarea(attrs={"rows": 18}),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ("body",)
        labels = {"body": "Izohingiz"}
        widgets = {
            "body": forms.Textarea(attrs={"rows": 3, "placeholder": "Fikringizni yozing..."}),
        }
