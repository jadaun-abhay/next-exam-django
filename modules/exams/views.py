from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from modules.attempts.models import Attempt
from modules.core.service import ServiceError, require_role
from modules.exams import selector, service
from modules.exams.forms import ExamForm
from modules.questions.service import AUTHORS


@login_required
def available(request):
    mine = {a.exam_id: a for a in Attempt.objects.filter(user=request.user)}
    rows = [{"exam": e, "attempt": mine.get(e.pk)} for e in selector.available_for(request.user)]
    return render(request, "exams/available.html", {"rows": rows})


@login_required
def manage(request):
    require_role(request.user, *AUTHORS)
    return render(request, "exams/manage.html", {"exams": selector.created_in_tenant(request.user)})


@login_required
def create(request):
    require_role(request.user, *AUTHORS)
    form = ExamForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        service.create_exam(request.user, form)
        messages.success(request, "Exam saved as a draft.")
        return redirect("exams:manage")
    return render(request, "exams/form.html", {"form": form})


@login_required
@require_POST
def publish(request, exam_id):
    try:
        service.publish_exam(request.user, exam_id)
        messages.success(request, "Exam published.")
    except ServiceError as e:
        messages.error(request, str(e))
    return redirect("exams:manage")
