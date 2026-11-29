from django.db import models


class StatusChoices(models.IntegerChoices):
    CREATED = 1
    UPDATED = 2
    DELETED = 3
