from modules.core.choices import StatusChoices
from modules.exams.models import Exam


def is_eligible(user, exam: Exam) -> bool:
    if exam.tenant_id != user.tenant_id:
        return False
    profile = getattr(user, "profile", None)
    for level in ("course", "department", "year"):
        wanted = getattr(exam, f"{level}_id")
        if wanted and (profile is None or getattr(profile, f"{level}_id") != wanted):
            return False
    return True


def published(exam_id=None):
    qs = Exam.objects.filter(is_published=True).exclude(status=StatusChoices.DELETED)
    return qs.filter(pk=exam_id) if exam_id else qs


def created_in_tenant(user):
    return (
        Exam.objects.filter(tenant_id=user.tenant_id)
        .exclude(status=StatusChoices.DELETED)
        .order_by("-created_at")
    )


def available_for(user) -> list[Exam]:
    # shortcut: audience filtered in Python; push into SQL if one tenant has thousands of exams.
    exams = published().filter(tenant_id=user.tenant_id).order_by("start_at")
    return [e for e in exams if is_eligible(user, e)]
