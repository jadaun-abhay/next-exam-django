from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from modules.core.service import require_role
from modules.questions import selector, service
from modules.questions.forms import OptionFormSet, QuestionForm
from modules.questions.models import Question


@login_required
def question_list(request):
    return render(request, "questions/list.html", {"questions": selector.tenant_questions(request.user)})


@login_required
def question_create(request):
    require_role(request.user, *service.AUTHORS)
    form = QuestionForm(request.POST or None)
    formset = OptionFormSet(request.POST or None, instance=Question())
    if request.method == "POST":
        valid = form.is_valid()
        formset.kind = form.cleaned_data["kind"] if valid else None
        if formset.is_valid() and valid:
            service.save_question(request.user, form, formset)
            messages.success(request, "Question saved.")
            return redirect("questions:list")
    return render(request, "questions/form.html", {"form": form, "formset": formset})
