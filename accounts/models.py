from django.contrib.auth.models import AbstractUser
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class CustomUser(AbstractUser):
    age = models.PositiveIntegerField(
        "yosh",
        null=True,
        blank=True,
        validators=[MinValueValidator(10), MaxValueValidator(120)],
    )

    class Meta(AbstractUser.Meta):
        verbose_name = "foydalanuvchi"
        verbose_name_plural = "foydalanuvchilar"

    def __str__(self):
        return self.get_full_name() or self.username
