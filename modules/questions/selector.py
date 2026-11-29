from modules.core.choices import StatusChoices
from modules.core.service import require_role
from modules.questions.models import Question
from modules.questions.service import AUTHORS


def tenant_questions(user):
    require_role(user, *AUTHORS)
    return (
        Question.objects.filter(tenant_id=user.tenant_id)
        .exclude(status=StatusChoices.DELETED)
        .prefetch_related("options")
        .order_by("-created_at")
    )
