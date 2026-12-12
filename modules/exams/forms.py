from django import forms

from modules.core.choices import StatusChoices
from modules.core.forms import TailwindFormMixin
from modules.exams.models import Exam
from modules.questions.models import Question


class ExamForm(TailwindFormMixin, forms.ModelForm):
    questions = forms.ModelMultipleChoiceField(
        queryset=Question.objects.none(), widget=forms.CheckboxSelectMultiple
    )

    class Meta:
        model = Exam
        fields = [
            "title", "subject", "course", "department", "year",
            "duration_minutes", "start_at", "end_at", "negative_ratio",
        ]
        widgets = {
            "start_at": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
            "end_at": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
        }

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["questions"].label_from_instance = lambda q: q.text
        self.fields["questions"].queryset = Question.objects.filter(
            tenant_id=user.tenant_id
        ).exclude(status=StatusChoices.DELETED).order_by("-created_at")

    def clean(self):
        data = super().clean()
        if data.get("start_at") and data.get("end_at") and data["end_at"] <= data["start_at"]:
            raise forms.ValidationError("The end must be after the start.")
        return data
