from django import forms
from django.core.exceptions import ValidationError
from django.forms import BaseInlineFormSet, inlineformset_factory

from modules.core.forms import TailwindFormMixin
from modules.questions.models import Option, Question


class QuestionForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = Question
        fields = ["subject", "text", "kind", "marks", "explanation"]
        widgets = {
            "text": forms.Textarea(attrs={"rows": 3}),
            "explanation": forms.Textarea(attrs={"rows": 2}),
        }


class OptionForm(TailwindFormMixin, forms.ModelForm):
    class Meta:
        model = Option
        fields = ["text", "is_correct"]
        widgets = {"text": forms.TextInput(attrs={"placeholder": "Option text"})}


class BaseOptionFormSet(BaseInlineFormSet):
    kind = None  # the view sets this from the question form before validating

    def clean(self):
        super().clean()
        if any(self.errors):
            return
        live = [f for f in self.forms if f.cleaned_data]
        if len(live) < 2:
            raise ValidationError("Add at least two options.")
        correct = sum(1 for f in live if f.cleaned_data.get("is_correct"))
        if correct == 0:
            raise ValidationError("Mark at least one option as correct.")
        if self.kind == Question.Kind.SINGLE and correct != 1:
            raise ValidationError("A single-choice question has exactly one correct option.")


OptionFormSet = inlineformset_factory(
    Question,
    Option,
    form=OptionForm,
    formset=BaseOptionFormSet,
    extra=4,
    can_delete=False,
)
