from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("questions/", include("modules.questions.urls")),
    path("exams/", include("modules.exams.urls")),
    path("attempts/", include("modules.attempts.urls")),
    path("", include("modules.web.urls")),
]
