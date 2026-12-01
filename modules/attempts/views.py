from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from modules.attempts import selector, service
from modules.attempts.forms import AnswerForm
from modules.core.service import ServiceError


@login_required
@require_POST
def start(request, exam_id):
    try:
        attempt = service.start(request.user, exam_id)
    except ServiceError as e:
        messages.error(request, str(e))
        return redirect("exams:available")
    return redirect("attempts:detail", attempt_id=attempt.pk)


@login_required
def detail(request, attempt_id):
    attempt = selector.get_attempt(request.user, attempt_id)
    return render(
        request,
        "attempts/attempt.html",
        {
            "attempt": attempt,
            "questions": selector.paper(attempt),
            "remaining": selector.remaining_seconds(attempt),
            "submitted": attempt.submitted_at is not None,
        },
    )


@login_required
@require_POST
def answer(request, attempt_id):
    """Autosave endpoint called by exam.js; the only JSON response in the app."""
    form = AnswerForm(request.POST)
    if not form.is_valid():
        return JsonResponse({"error": "Invalid answer."}, status=400)
    try:
        service.save_answer(
            request.user,
            attempt_id,
            form.cleaned_data["question_id"],
            [o.pk for o in form.cleaned_data["option_id"]],
        )
    except service.AttemptClosed as e:
        return JsonResponse({"error": str(e)}, status=409)
    except ServiceError as e:
        return JsonResponse({"error": str(e)}, status=400)
    return JsonResponse({"ok": True})


@login_required
@require_POST
def submit(request, attempt_id):
    service.submit(request.user, attempt_id)
    return redirect("attempts:detail", attempt_id=attempt_id)
