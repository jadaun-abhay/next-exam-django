from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from modules.attempts.models import Attempt
from modules.core.service import require_role
from modules.exams import selector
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
