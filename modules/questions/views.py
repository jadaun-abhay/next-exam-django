from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from modules.questions import selector


@login_required
def question_list(request):
    return render(request, "questions/list.html", {"questions": selector.tenant_questions(request.user)})
