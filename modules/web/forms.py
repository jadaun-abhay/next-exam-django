from django.contrib.auth.forms import AuthenticationForm

from modules.core.forms import TailwindFormMixin


class LoginForm(TailwindFormMixin, AuthenticationForm):
    pass
