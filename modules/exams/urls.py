from django.urls import path

from modules.exams import views

app_name = "exams"

urlpatterns = [
    path("", views.available, name="available"),
    path("manage/", views.manage, name="manage"),
    path("new/", views.create, name="create"),
    path("<uuid:exam_id>/publish/", views.publish, name="publish"),
]
