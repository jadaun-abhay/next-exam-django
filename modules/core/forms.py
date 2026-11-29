from django import forms

from modules.core.choices import StatusChoices
from modules.core.models import Dropdown


def _dropdown_label(d: Dropdown) -> str:
    return f"{d.parent.label} › {d.label}" if d.parent else d.label


# Defined in client/src/styles/app.css, where they follow the light/dark theme.
INPUT = "input"
CHECK = "check"


class TailwindFormMixin:
    """Gives every widget Tailwind classes, so templates stay free of per-field styling."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field, forms.ModelChoiceField) and field.queryset.model is Dropdown:
                field.queryset = (
                    Dropdown.objects.exclude(status=StatusChoices.DELETED)
                    .select_related("parent")
                    .order_by("parent__label", "label")
                )
                field.label_from_instance = _dropdown_label
            widget = field.widget
            checkable = isinstance(widget, (forms.CheckboxInput, forms.CheckboxSelectMultiple, forms.RadioSelect))
            widget.attrs["class"] = f"{widget.attrs.get('class', '')} {CHECK if checkable else INPUT}".strip()
