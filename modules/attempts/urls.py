from django.urls import path

from modules.attempts import views

app_name = "attempts"

urlpatterns = [
    path("start/<uuid:exam_id>/", views.start, name="start"),
    path("<uuid:attempt_id>/", views.detail, name="detail"),
    path("<uuid:attempt_id>/answer/", views.answer, name="answer"),
    path("<uuid:attempt_id>/submit/", views.submit, name="submit"),
]
