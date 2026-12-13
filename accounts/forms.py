from django.contrib.auth.forms import UserChangeForm, UserCreationForm

from .models import CustomUser


class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ("username", "first_name", "last_name", "email", "age")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Email ixtiyoriy emas: parolni tiklash uchun kerak bo'ladi.
        self.fields["email"].required = True


class CustomUserChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = CustomUser
        fields = ("username", "first_name", "last_name", "email", "age")
