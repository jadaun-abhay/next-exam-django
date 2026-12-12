from django.test import TestCase
from django.urls import reverse

from modules.core.choices import StatusChoices
from modules.core.models import Role, Tenant, User
from modules.questions.models import Question


class QuestionCreateTests(TestCase):
    """All data below is fictional."""

    def setUp(self):
        tenant = Tenant.objects.create(name="Demo College", code="demo", status=StatusChoices.CREATED)
        faculty = User.objects.create_user("faculty@example.test", "pw-for-tests", tenant=tenant)
        faculty.roles.add(Role.objects.create(name="faculty", status=StatusChoices.CREATED))
        self.client.force_login(faculty)

    def post(self, correct_flags, kind=1):
        data = {
            "text": "Pick one", "kind": kind, "marks": "1", "explanation": "",
            "options-TOTAL_FORMS": 4, "options-INITIAL_FORMS": 0,
            "options-MIN_NUM_FORMS": 0, "options-MAX_NUM_FORMS": 1000,
        }
        for i, flag in enumerate(correct_flags):
            data[f"options-{i}-text"] = f"opt {i}"
            if flag:
                data[f"options-{i}-is_correct"] = "on"
        return self.client.post(reverse("questions:create"), data)

    def test_authoring_pages_render_with_tailwind_widgets(self):
        for name in ["questions:list", "questions:create", "exams:manage", "exams:create", "exams:available"]:
            r = self.client.get(reverse(name))
            self.assertEqual(r.status_code, 200, name)
        self.assertContains(self.client.get(reverse("questions:create")), 'class="input"')
        self.client.logout()
        self.assertContains(self.client.get(reverse("web:login")), 'class="input"')

    def test_single_choice_with_one_correct_option_saves(self):
        r = self.post([True, False])
        self.assertRedirects(r, reverse("questions:list"))
        q = Question.objects.get()
        self.assertEqual(q.options.count(), 2)

    def test_single_choice_with_two_correct_options_is_rejected(self):
        self.assertEqual(self.post([True, True]).status_code, 200)
        self.assertFalse(Question.objects.exists())

    def test_multiple_choice_allows_several_correct(self):
        self.post([True, True, False], kind=2)
        self.assertEqual(Question.objects.count(), 1)

    def test_needs_two_options_and_a_correct_one(self):
        self.post([True])
        self.post([False, False])
        self.assertFalse(Question.objects.exists())
