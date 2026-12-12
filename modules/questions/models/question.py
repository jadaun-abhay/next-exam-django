from django.conf import settings
from django.db import models

from modules.core.models import BaseModel, Dropdown, Tenant


class Question(BaseModel):
    class Kind(models.IntegerChoices):
        SINGLE = 1
        MULTIPLE = 2

    tenant = models.ForeignKey(Tenant, on_delete=models.PROTECT, related_name="+")
    subject = models.ForeignKey(
        Dropdown, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    text = models.TextField()
    kind = models.IntegerField(choices=Kind, default=Kind.SINGLE)
    marks = models.DecimalField(max_digits=5, decimal_places=2, default=1)
    explanation = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="+"
    )

    def __str__(self) -> str:
        return self.text[:60]


class Option(BaseModel):
    question = models.ForeignKey(
        Question, on_delete=models.CASCADE, related_name="options"
    )
    text = models.TextField()
    is_correct = models.BooleanField(default=False)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order"]
