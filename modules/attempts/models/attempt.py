from django.conf import settings
from django.db import models

from modules.core.models import BaseModel


class Attempt(BaseModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="attempts"
    )
    exam = models.ForeignKey(
        "exams.Exam", on_delete=models.PROTECT, related_name="attempts"
    )
    started_at = models.DateTimeField()
    deadline = models.DateTimeField()  # set by the server; the browser only displays it
    submitted_at = models.DateTimeField(null=True, blank=True)
    score = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    total_marks = models.DecimalField(
        max_digits=7, decimal_places=2, null=True, blank=True
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "exam"], name="uniq_user_exam")
        ]


class AttemptAnswer(BaseModel):
    attempt = models.ForeignKey(
        Attempt, on_delete=models.CASCADE, related_name="answers"
    )
    question = models.ForeignKey(
        "questions.Question", on_delete=models.PROTECT, related_name="+"
    )
    selected = models.ManyToManyField("questions.Option", blank=True, related_name="+")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["attempt", "question"], name="uniq_attempt_question"
            )
        ]
