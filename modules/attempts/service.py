from datetime import timedelta
from decimal import Decimal

from django.db import transaction
from django.http import Http404
from django.utils import timezone

from modules.attempts.models import Attempt, AttemptAnswer
from modules.core.choices import StatusChoices
from modules.core.service import ServiceError
from modules.exams import selector as exams
from modules.exams.models import ExamQuestion
from modules.questions.models import Option, Question


class AttemptClosed(ServiceError):
    pass


def start(user, exam_id) -> Attempt:
    """Start the attempt, or resume it - the deadline is fixed on first start."""
    exam = exams.published(exam_id).first()
    if exam is None or not exams.is_eligible(user, exam):
        raise Http404

    attempt = Attempt.objects.filter(user=user, exam=exam).first()
    if attempt is None:
        now = timezone.now()
        if not exam.start_at <= now <= exam.end_at:
            raise ServiceError("This exam is not open right now.")
        # Unique (user, exam) makes a double-click race resolve to one row.
        attempt, _ = Attempt.objects.get_or_create(
            user=user,
            exam=exam,
            defaults=dict(
                started_at=now,
                deadline=min(now + timedelta(minutes=exam.duration_minutes), exam.end_at),
                status=StatusChoices.CREATED,
            ),
        )
    return finalize_if_expired(attempt)


def _locked(user, attempt_id) -> Attempt:
    # Other users' attempts look like they don't exist.
    attempt = (
        Attempt.objects.select_for_update()
        .filter(pk=attempt_id, user=user)
        .select_related("exam")
        .first()
    )
    if attempt is None:
        raise Http404
    return attempt


def _evaluate(attempt: Attempt) -> None:
    # shortcut: live question data, not a snapshot, and no partial credit on
    # multiple-select; snapshot at start if creators may edit running exams.
    chosen = {
        a.question_id: {o.pk for o in a.selected.all()}
        for a in attempt.answers.prefetch_related("selected")
    }
    score = total = Decimal(0)
    for eq in ExamQuestion.objects.filter(exam=attempt.exam).select_related("question"):
        marks = eq.question.marks
        total += marks
        picked = chosen.get(eq.question_id)
        if not picked:
            continue
        correct = set(
            Option.objects.filter(question=eq.question, is_correct=True).values_list("pk", flat=True)
        )
        score += marks if picked == correct else -marks * attempt.exam.negative_ratio
    attempt.submitted_at = min(timezone.now(), attempt.deadline)
    attempt.score, attempt.total_marks = score, total
    attempt.status = StatusChoices.UPDATED
    attempt.save()


def finalize_if_expired(attempt: Attempt) -> Attempt:
    if attempt.submitted_at is None and timezone.now() > attempt.deadline:
        with transaction.atomic():
            attempt = _locked(attempt.user, attempt.pk)
            if attempt.submitted_at is None:
                _evaluate(attempt)
    return attempt


def submit(user, attempt_id) -> Attempt:
    """Idempotent: a repeat call returns the stored result without re-scoring."""
    with transaction.atomic():
        attempt = _locked(user, attempt_id)
        if attempt.submitted_at is None:
            _evaluate(attempt)
    return attempt


def save_answer(user, attempt_id, question_id, option_ids) -> None:
    option_ids = set(option_ids)
    with transaction.atomic():
        attempt = _locked(user, attempt_id)
        closed = attempt.submitted_at is not None
        if not closed and timezone.now() > attempt.deadline:
            _evaluate(attempt)  # time is up: the server auto-submits
            closed = True
        if not closed:
            if not ExamQuestion.objects.filter(exam_id=attempt.exam_id, question_id=question_id).exists():
                raise ServiceError("Question is not part of this exam.")
            question = Question.objects.get(pk=question_id)
            options = list(Option.objects.filter(question=question, pk__in=option_ids))
            if len(options) != len(option_ids):
                raise ServiceError("Invalid option.")
            if len(options) > 1 and question.kind != Question.Kind.MULTIPLE:
                raise ServiceError("Only one option allowed.")
            answer, _ = AttemptAnswer.objects.get_or_create(
                attempt=attempt, question=question, defaults=dict(status=StatusChoices.CREATED)
            )
            answer.selected.set(options)
    if closed:
        raise AttemptClosed("This attempt is closed.")
