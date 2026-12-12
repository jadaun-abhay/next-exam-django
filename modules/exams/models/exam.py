from django.conf import settings
from django.db import models

from modules.core.models import BaseModel, Dropdown, Tenant


class Exam(BaseModel):
    tenant = models.ForeignKey(Tenant, on_delete=models.PROTECT, related_name="+")
    title = models.CharField(max_length=200)
    subject = models.ForeignKey(
        Dropdown, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    # Audience: a null level means "everyone at that level".
    course = models.ForeignKey(
        Dropdown, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    department = models.ForeignKey(
        Dropdown, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    year = models.ForeignKey(
        Dropdown, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    duration_minutes = models.PositiveSmallIntegerField()
    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    negative_ratio = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0,
        help_text="Fraction of a question's marks deducted for a wrong answer (0.25 = 1/4).",
    )
    is_published = models.BooleanField(default=False)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="+"
    )
    questions = models.ManyToManyField(
        "questions.Question", through="ExamQuestion", related_name="exams"
    )

    def __str__(self) -> str:
        return self.title


class ExamQuestion(BaseModel):
    exam = models.ForeignKey(
        Exam, on_delete=models.CASCADE, related_name="exam_questions"
    )
    question = models.ForeignKey(
        "questions.Question", on_delete=models.PROTECT, related_name="+"
    )
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(
                fields=["exam", "question"], name="uniq_exam_question"
            )
        ]
