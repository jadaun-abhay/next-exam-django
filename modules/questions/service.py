from django.db import transaction

from modules.core.choices import StatusChoices
from modules.core.service import require_role
from modules.questions.models import Question

AUTHORS = ("admin", "coe", "hod", "faculty")


def save_question(user, form, formset) -> Question:
    """Persist a validated QuestionForm + OptionFormSet together."""
    require_role(user, *AUTHORS)
    with transaction.atomic():
        question = form.save(commit=False)
        question.tenant_id = user.tenant_id
        question.created_by = user
        question.status = StatusChoices.CREATED
        question.save()
        formset.instance = question
        for order, option in enumerate(formset.save(commit=False)):
            option.order = order
            option.status = StatusChoices.CREATED
            option.save()
    return question
