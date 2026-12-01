from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from modules.attempts import service
from modules.attempts.models import Attempt, AttemptAnswer
from modules.core.choices import StatusChoices
from modules.core.models import Dropdown, Profile, Role, Tenant, User
from modules.exams.models import Exam, ExamQuestion
from modules.questions.models import Option, Question

S = StatusChoices.CREATED
PASSWORD = "demo-pass-123"
SINGLE, MULTI = Question.Kind.SINGLE, Question.Kind.MULTIPLE

# (subject, text, kind, marks, explanation, [(option, is_correct), ...])
QUESTIONS = [
    ("Data Structures", "What is the time complexity of binary search on a sorted array?", SINGLE, 1,
     "Each step halves the search range.",
     [("O(n)", 0), ("O(log n)", 1), ("O(n log n)", 0), ("O(1)", 0)]),
    ("Data Structures", "Which data structure follows the LIFO principle?", SINGLE, 1,
     "A stack removes the most recently added item first.",
     [("Queue", 0), ("Stack", 1), ("Heap", 0), ("Graph", 0)]),
    ("Data Structures", "Which of these are linear data structures?", MULTI, 2,
     "A binary tree is hierarchical, not linear.",
     [("Array", 1), ("Linked list", 1), ("Stack", 1), ("Binary tree", 0)]),
    ("Data Structures", "What is the worst-case time complexity of quicksort?", SINGLE, 1,
     "A consistently bad pivot gives n levels of n work.",
     [("O(n log n)", 0), ("O(n)", 0), ("O(n²)", 1), ("O(log n)", 0)]),
    ("Data Structures", "Which traversal of a binary search tree visits keys in sorted order?", SINGLE, 1,
     "In-order visits left, node, right.",
     [("Pre-order", 0), ("In-order", 1), ("Post-order", 0), ("Level-order", 0)]),
    ("Data Structures", "Which of these sorting algorithms are stable?", MULTI, 2,
     "Merge sort and insertion sort keep equal keys in their original order.",
     [("Merge sort", 1), ("Insertion sort", 1), ("Quick sort", 0), ("Heap sort", 0)]),
    ("Operating Systems", "Which scheduling algorithm can cause starvation without aging?", SINGLE, 1,
     "Low-priority processes may never get the CPU.",
     [("Round robin", 0), ("First come first served", 0), ("Priority scheduling", 1), ("None of these", 0)]),
    ("Operating Systems", "Which conditions must all hold for a deadlock to occur?", MULTI, 2,
     "These are the four Coffman conditions.",
     [("Mutual exclusion", 1), ("Hold and wait", 1), ("No pre-emption", 1), ("Circular wait", 1), ("Time slicing", 0)]),
    ("Operating Systems", "Which memory management scheme suffers from internal fragmentation?", SINGLE, 1,
     "The last page of a process is rarely full.",
     [("Paging", 1), ("Dynamic partitioning", 0), ("Compaction", 0), ("Swapping", 0)]),
    ("Operating Systems", "What does a semaphore's wait() operation do?", SINGLE, 1,
     "It decrements the value and blocks the caller if the value is negative.",
     [("Increments the value", 0), ("Decrements the value and may block", 1), ("Resets the value", 0), ("Kills the process", 0)]),
]


class Command(BaseCommand):
    help = "Load fictional demo data for the UI. Safe to re-run."

    @transaction.atomic
    def handle(self, *args, **options):
        now = timezone.now()
        tenant, _ = Tenant.objects.get_or_create(code="demo", defaults=dict(name="Demo College", status=S))

        def dropdown(label, parent=None):
            return Dropdown.objects.get_or_create(label=label, parent=parent, defaults=dict(status=S))[0]

        course = dropdown("B.Tech")
        dept = dropdown("Computer Science", course)
        year = dropdown("2nd Year", dept)
        subjects_root = dropdown("Subjects")
        subject = {n: dropdown(n, subjects_root) for n in ("Data Structures", "Operating Systems")}

        def user(email, role, first, **extra):
            u = User.objects.filter(email=email).first()
            if u is None:
                make = User.objects.create_superuser if extra.get("is_superuser") else User.objects.create_user
                u = make(email, PASSWORD, tenant=tenant, first_name=first, last_name="(demo)", **extra)
            u.roles.add(Role.objects.get_or_create(name=role, defaults=dict(status=S))[0])
            return u

        faculty = user("faculty@example.test", "faculty", "Demo Faculty")
        student = user("student@example.test", "student", "Demo Student")
        student2 = user("student2@example.test", "student", "Demo Student Two")
        user("admin@example.test", "admin", "Demo Admin", is_superuser=True)
        for s in (student, student2):
            Profile.objects.get_or_create(
                user=s, defaults=dict(course=course, department=dept, year=year, status=S)
            )

        bank = {}
        for subj, text, kind, marks, why, options in QUESTIONS:
            q, created = Question.objects.get_or_create(
                tenant=tenant, text=text,
                defaults=dict(subject=subject[subj], kind=kind, marks=marks, explanation=why,
                              created_by=faculty, status=S),
            )
            if created:
                Option.objects.bulk_create(
                    Option(question=q, text=t, is_correct=bool(ok), order=i, status=S)
                    for i, (t, ok) in enumerate(options)
                )
            bank[text] = q
        qs = list(bank.values())

        def exam(title, questions, *, start, end, minutes, published=True, audience=True, subj=None):
            e, created = Exam.objects.get_or_create(
                tenant=tenant, title=title,
                defaults=dict(
                    subject=subject[subj] if subj else None,
                    course=course if audience else None,
                    department=dept if audience else None,
                    year=year if audience else None,
                    duration_minutes=minutes, start_at=start, end_at=end,
                    negative_ratio="0.25", is_published=published, created_by=faculty, status=S,
                ),
            )
            if created:
                ExamQuestion.objects.bulk_create(
                    ExamQuestion(exam=e, question=q, order=i, status=S) for i, q in enumerate(questions)
                )
            return e

        ds_test = exam("Data Structures: Unit Test 1", qs[:6], start=now - timedelta(hours=2),
                       end=now + timedelta(days=7), minutes=20, subj="Data Structures")
        os_quiz = exam("Operating Systems: Quiz 1", qs[6:], start=now - timedelta(days=30),
                       end=now + timedelta(days=30), minutes=15, audience=False, subj="Operating Systems")
        exam("Data Structures: Mid-Sem Practice", qs[:6], start=now + timedelta(days=3),
             end=now + timedelta(days=4), minutes=30, subj="Data Structures")
        exam("Operating Systems: Unit Test 2 (draft)", qs[6:], start=now + timedelta(days=10),
             end=now + timedelta(days=11), minutes=25, published=False, subj="Operating Systems")

        # A finished attempt, so the result screen has something to show.
        if not Attempt.objects.filter(user=student, exam=os_quiz).exists():
            done = Attempt.objects.create(
                user=student, exam=os_quiz, started_at=now - timedelta(days=2),
                deadline=now - timedelta(days=2) + timedelta(minutes=15), status=S,
            )
            picks = {qs[6]: [2], qs[7]: [0, 1, 2, 3], qs[8]: [1], qs[9]: [1]}  # q9 deliberately wrong
            for q, idx in picks.items():
                ans = AttemptAnswer.objects.create(attempt=done, question=q, status=S)
                opts = list(q.options.all())
                ans.selected.set([opts[i] for i in idx])
            service.finalize_if_expired(done)

        # An attempt in progress for the second student.
        if not Attempt.objects.filter(user=student2, exam=ds_test).exists():
            running = service.start(student2, ds_test.pk)
            service.save_answer(student2, running.pk, qs[0].pk, [qs[0].options.get(is_correct=True).pk])

        self.stdout.write(self.style.SUCCESS(
            f"Demo data ready. Log in as faculty@example.test, student@example.test, "
            f"student2@example.test or admin@example.test (password: {PASSWORD})."
        ))
