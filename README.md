# Exam Nexus

An online examination portal for colleges, built as a full-stack Django application. Faculty build a
question bank and publish timed exams; students take them in the browser; marks are calculated on the
server.

## What it does today

- **Question bank:** single-choice and multiple-select questions with explanations, reusable across exams.
- **Exams:** duration, open and close window, negative marking, and an audience (course, department, year).
  Exams stay as drafts until published.
- **Taking an exam:** a server-controlled deadline, a countdown in the browser, answers that autosave,
  resume after a refresh, and auto-submit when time runs out.
- **Results:** score, correct answers and explanations are shown only after submission.
- **Colleges (tenants):** users, questions and exams belong to a college and are never shown to another.
- **Light and dark theme.**

Not built yet: password reset, student registration, reports and analytics, question-paper patterns,
and the faculty/HOD/CoE workflows from the earlier version of this project.

## How it is built

A Django project that renders its own pages. There is no separate API and no JavaScript framework.

| Layer | Tools |
| --- | --- |
| Backend | Python 3.14, Django 6, MySQL |
| Pages | Django templates and forms |
| Styling | Tailwind CSS 4 |
| Browser code | TypeScript (countdown, autosave, theme toggle), bundled by Vite |
| App discovery | `jadaun` (finds and installs the apps; routes are written by hand in `urls.py`) |

```
config/        settings and the root urls.py
modules/
  core/        base model, Dropdown, Tenant, Role, User, Profile
  questions/   question bank
  exams/       exams, publishing, who can take what
  attempts/    start, autosave, submit and scoring
  web/         shared layout, login, demo data command
client/        Vite + TypeScript + Tailwind project
```

Each app keeps the same layers: `models/`, `forms.py`, `views.py`, `service.py` (changes data),
`selector.py` (reads data), `templates/`, `tests/`.

## Running it

You need Python 3.14, [uv](https://docs.astral.sh/uv/), Node 20 or newer, a MySQL database, and the
`jadaun` package checked out next to this folder (`../jadaun`).

```bash
uv sync
cp .env.example .env                    # set SECRET_KEY and DATABASE_URL

cd client && npm install && npm run build && cd ..

.venv/bin/python manage.py makemigrations core questions exams attempts
.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_demo    # optional: fictional demo data
.venv/bin/python manage.py runserver
```

`seed_demo` creates four demo accounts (`faculty@`, `student@`, `student2@`, `admin@example.test`).
It prints the demo password; use it for local testing only.

While working on templates or TypeScript, run `npm run watch` inside `client/` so the styles rebuild on save.
For hot reload, run `npm run dev` and start Django with `VITE_DEV=True`.

## Tests

```bash
DATABASE_URL=sqlite:///:memory: .venv/bin/python manage.py test modules
cd client && npm run typecheck
```

## Known limits

- Marks are calculated from the live question data, not a copy taken when the attempt starts.
- Multiple-select questions are all-or-nothing.
- Login has no rate limiting yet.
- Tailwind and Vite output must be built (`npm run build`) before Django can serve the styles.
