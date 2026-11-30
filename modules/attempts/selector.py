from modules.attempts import service
from modules.attempts.models import Attempt
from django.http import Http404
from modules.exams.models import ExamQuestion
from django.utils import timezone


def get_attempt(user, attempt_id) -> Attempt:
    attempt = Attempt.objects.filter(pk=attempt_id, user=user).select_related("exam").first()
    if attempt is None:
        raise Http404
    return service.finalize_if_expired(attempt)


def remaining_seconds(attempt: Attempt) -> int:
    if attempt.submitted_at:
        return 0
    return max(0, int((attempt.deadline - timezone.now()).total_seconds()))


def paper(attempt: Attempt) -> list[dict]:
    """Questions as the student may see them: correct answers appear only after submit."""
    reveal = attempt.submitted_at is not None
    chosen = {
        a.question_id: [o.pk for o in a.selected.all()]
        for a in attempt.answers.prefetch_related("selected")
    }
    rows = ExamQuestion.objects.filter(exam_id=attempt.exam_id).select_related(
        "question"
    ).prefetch_related("question__options")
    out = []
    for eq in rows:
        q = eq.question
        row = {
            "id": q.pk,
            "text": q.text,
            "kind": q.kind,
            "marks": q.marks,
            "selected": chosen.get(q.pk, []),
            "options": [
                {"id": o.pk, "text": o.text, **({"is_correct": o.is_correct} if reveal else {})}
                for o in q.options.all()
            ],
        }
        if reveal:
            row["explanation"] = q.explanation
        out.append(row)
    return out
