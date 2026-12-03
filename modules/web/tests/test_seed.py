from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from modules.attempts.models import Attempt
from modules.core.models import User
from modules.exams.models import Exam
from modules.questions.models import Question


class SeedDemoTests(TestCase):
    def test_seed_is_repeatable_and_pages_show_it(self):
        call_command("seed_demo", verbosity=0)
        call_command("seed_demo", verbosity=0)  # second run must not duplicate anything
        self.assertEqual(
            (User.objects.count(), Question.objects.count(), Exam.objects.count(), Attempt.objects.count()),
            (4, 10, 4, 2),
        )

        self.client.force_login(User.objects.get(email="student@example.test"))
        page = self.client.get(reverse("exams:available"))
        self.assertContains(page, "Data Structures: Unit Test 1")
        self.assertContains(page, "Completed")
        self.assertNotContains(page, "(draft)")

        done = Attempt.objects.get(user__email="student@example.test")
        self.assertEqual((str(done.score), str(done.total_marks)), ("3.75", "5.00"))
        self.assertContains(self.client.get(reverse("attempts:detail", args=[done.pk])), "Your score")

        self.client.force_login(User.objects.get(email="faculty@example.test"))
        self.assertContains(self.client.get(reverse("exams:create")), "B.Tech › Computer Science")
