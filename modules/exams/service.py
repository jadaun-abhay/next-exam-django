from django.db import transaction
from django.http import Http404

from modules.core.choices import StatusChoices
from modules.core.service import ServiceError, require_role
from modules.exams.models import Exam, ExamQuestion
from modules.questions.service import AUTHORS


def create_exam(user, form) -> Exam:
    """Persist a validated ExamForm; its `questions` choices are already tenant-scoped."""
    require_role(user, *AUTHORS)
    with transaction.atomic():
        exam = form.save(commit=False)
        exam.tenant_id = user.tenant_id
        exam.created_by = user
        exam.status = StatusChoices.CREATED
        exam.save()
        ExamQuestion.objects.bulk_create(
            ExamQuestion(exam=exam, question=q, order=i, status=StatusChoices.CREATED)
            for i, q in enumerate(form.cleaned_data["questions"])
        )
    return exam


def publish_exam(user, exam_id) -> Exam:
    require_role(user, *AUTHORS)
    exam = Exam.objects.filter(pk=exam_id, tenant_id=user.tenant_id).first()
    if exam is None:
        raise Http404
    if not exam.exam_questions.exists():
        raise ServiceError("Add questions before publishing.")
    exam.is_published = True
    exam.save(update_fields=["is_published", "updated_at"])
    return exam
