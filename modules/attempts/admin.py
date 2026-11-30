from django.contrib import admin

from modules.attempts import models

admin.site.register([getattr(models, n) for n in models.__all__])
