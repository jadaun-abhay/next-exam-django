from modules.questions.service import AUTHORS


def nav(request):
    user = request.user
    can_author = user.is_authenticated and (
        user.is_superuser or user.roles.filter(name__in=AUTHORS).exists()
    )
    return {"can_author": can_author}
