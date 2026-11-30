from django import forms

from modules.questions.models import Option


class AnswerForm(forms.Form):
    """Autosave payload: question_id plus zero or more option_id values."""

    question_id = forms.UUIDField()
    option_id = forms.ModelMultipleChoiceField(queryset=Option.objects.all(), required=False)
