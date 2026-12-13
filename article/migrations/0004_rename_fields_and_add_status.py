import django.utils.timezone
from django.db import migrations, models


def clear_null_photos(apps, schema_editor):
    """`photo` maydonini NOT NULL qilishdan oldin NULL qiymatlarni bo'shatamiz."""
    Article = apps.get_model("article", "Article")
    Article.objects.filter(photo__isnull=True).update(photo="")


class Migration(migrations.Migration):

    dependencies = [
        ("article", "0003_comment"),
    ]

    operations = [
        migrations.RenameField(
            model_name="article",
            old_name="date",
            new_name="created_at",
        ),
        migrations.RenameField(
            model_name="comment",
            old_name="comment",
            new_name="body",
        ),
        migrations.RunPython(clear_null_photos, migrations.RunPython.noop),
        migrations.AddField(
            model_name="article",
            name="status",
            field=models.CharField(
                choices=[("draft", "Qoralama"), ("published", "E'lon qilingan")],
                default="published",
                max_length=10,
                verbose_name="holati",
            ),
        ),
        migrations.AddField(
            model_name="article",
            name="updated_at",
            field=models.DateTimeField(
                auto_now=True,
                default=django.utils.timezone.now,
                verbose_name="tahrirlangan sana",
            ),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="comment",
            name="created_at",
            field=models.DateTimeField(
                auto_now_add=True,
                default=django.utils.timezone.now,
                verbose_name="sana",
            ),
            preserve_default=False,
        ),
    ]
