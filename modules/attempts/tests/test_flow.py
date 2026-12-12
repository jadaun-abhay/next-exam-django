from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from modules.attempts import selector, service
from modules.attempts.models import Attempt
from modules.core.choices import StatusChoices
from modules.core.models import Role, Tenant, User
from modules.exams.models import Exam, ExamQuestion
from modules.questions.models import Option, Question

S = StatusChoices.CREATED


def make_user(email, tenant, role=None):
    user = User.objects.create_user(email, "pw-for-tests", tenant=tenant)
    if role:
        user.roles.add(Role.objects.get_or_create(name=role, defaults={"status": S})[0])
    return user


class AttemptFlowTests(TestCase):
    """All data below is fictional."""

    @classmethod
    def setUpTestData(cls):
        cls.tenant = Tenant.objects.create(name="Demo College", code="demo", status=S)
        cls.other_tenant = Tenant.objects.create(name="Other College", code="other", status=S)
        cls.faculty = make_user("faculty@example.test", cls.tenant, "faculty")
        cls.student = make_user("student@example.test", cls.tenant, "student")
        cls.rival = make_user("rival@example.test", cls.tenant, "student")
        cls.outsider = make_user("outsider@example.test", cls.other_tenant, "student")

        now = timezone.now()
        cls.exam = Exam.objects.create(
            tenant=cls.tenant, title="Demo test", duration_minutes=30,
            start_at=now - timedelta(hours=1), end_at=now + timedelta(hours=1),
            negative_ratio=Decimal("0.25"), is_published=True,
            created_by=cls.faculty, status=S,
        )
        cls.q1, cls.q1_right, cls.q1_wrong = cls._question(cls.faculty, 2, "2 + 2 = ?", Question.Kind.SINGLE)
        cls.q2, cls.q2_right, cls.q2_wrong = cls._question(cls.faculty, 4, "Capital of France?", Question.Kind.SINGLE)
        for i, q in enumerate([cls.q1, cls.q2]):
            ExamQuestion.objects.create(exam=cls.exam, question=q, order=i, status=S)

    @classmethod
    def _question(cls, user, marks, text, kind):
        q = Question.objects.create(
            tenant=cls.tenant, text=text, kind=kind, marks=marks, created_by=user, status=S
        )
        right = Option.objects.create(question=q, text="right", is_correct=True, status=S)
        wrong = Option.objects.create(question=q, text="wrong", is_correct=False, status=S)
        return q, right, wrong

    def test_start_is_resumable_and_deadline_is_fixed_by_server(self):
        a = service.start(self.student, self.exam.pk)
        again = service.start(self.student, self.exam.pk)
        self.assertEqual(a.pk, again.pk)
        self.assertEqual(a.deadline - a.started_at, timedelta(minutes=30))
        self.assertEqual(Attempt.objects.count(), 1)

    def test_scoring_with_negative_marking(self):
        a = service.start(self.student, self.exam.pk)
        service.save_answer(self.student, a.pk, self.q1.pk, [self.q1_right.pk])  # +2
        service.save_answer(self.student, a.pk, self.q2.pk, [self.q2_wrong.pk])  # -4 * 0.25
        done = service.submit(self.student, a.pk)
        self.assertEqual(done.score, Decimal("1.00"))
        self.assertEqual(done.total_marks, Decimal("6.00"))

    def test_submit_twice_scores_once(self):
        a = service.start(self.student, self.exam.pk)
        service.save_answer(self.student, a.pk, self.q1.pk, [self.q1_right.pk])
        first = service.submit(self.student, a.pk)
        second = service.submit(self.student, a.pk)
        self.assertEqual((first.score, first.submitted_at), (second.score, second.submitted_at))

    def test_answers_are_frozen_after_submit(self):
        a = service.start(self.student, self.exam.pk)
        service.submit(self.student, a.pk)
        with self.assertRaises(service.AttemptClosed):
            service.save_answer(self.student, a.pk, self.q1.pk, [self.q1_right.pk])

    def test_expired_attempt_is_auto_submitted_and_rejects_answers(self):
        a = service.start(self.student, self.exam.pk)
        service.save_answer(self.student, a.pk, self.q1.pk, [self.q1_right.pk])
        Attempt.objects.filter(pk=a.pk).update(deadline=timezone.now() - timedelta(seconds=1))
        with self.assertRaises(service.AttemptClosed):
            service.save_answer(self.student, a.pk, self.q2.pk, [self.q2_right.pk])
        a.refresh_from_db()
        self.assertIsNotNone(a.submitted_at)
        self.assertEqual(a.score, Decimal("2.00"))  # the late answer did not count

    def test_other_users_cannot_touch_an_attempt(self):
        a = service.start(self.student, self.exam.pk)
        client = self.client
        client.force_login(self.rival)
        self.assertEqual(client.get(reverse("attempts:detail", args=[a.pk])).status_code, 404)
        r = client.post(reverse("attempts:answer", args=[a.pk]), {"question_id": self.q1.pk, "option_id": [self.q1_right.pk]})
        self.assertEqual(r.status_code, 404)
        self.assertEqual(client.post(reverse("attempts:submit", args=[a.pk])).status_code, 404)

    def test_other_tenant_cannot_start_exam(self):
        self.client.force_login(self.outsider)
        r = self.client.post(reverse("attempts:start", args=[self.exam.pk]))
        self.assertEqual(r.status_code, 404)
        self.assertFalse(Attempt.objects.exists())

    def test_correct_answers_hidden_until_submit(self):
        a = service.start(self.student, self.exam.pk)
        self.assertNotIn("is_correct", str(selector.paper(a)))
        done = service.submit(self.student, a.pk)
        self.assertIn("is_correct", str(selector.paper(done)))

    def test_autosave_endpoint_and_pages(self):
        self.client.force_login(self.student)
        r = self.client.get(reverse("exams:available"))
        self.assertContains(r, "Demo test")
        r = self.client.post(reverse("attempts:start", args=[self.exam.pk]))
        a = Attempt.objects.get()
        self.assertRedirects(r, reverse("attempts:detail", args=[a.pk]))
        self.assertEqual(self.client.get(r.url).status_code, 200)
        r = self.client.post(
            reverse("attempts:answer", args=[a.pk]),
            {"question_id": self.q1.pk, "option_id": [self.q1_right.pk]},
        )
        self.assertEqual(r.status_code, 200)
        # option from a different question is rejected
        r = self.client.post(
            reverse("attempts:answer", args=[a.pk]),
            {"question_id": self.q1.pk, "option_id": [self.q2_right.pk]},
        )
        self.assertEqual(r.status_code, 400)

    def test_student_cannot_open_authoring_pages(self):
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(reverse("questions:list")).status_code, 403)
        self.assertEqual(self.client.get(reverse("exams:manage")).status_code, 403)
