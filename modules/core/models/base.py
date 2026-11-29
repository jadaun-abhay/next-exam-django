import uuid

from django.db import models

from modules.core.choices import StatusChoices


class BaseModel(models.Model):
    uuid = models.UUIDField(primary_key=True, default=uuid.uuid7, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    status = models.IntegerField(choices=StatusChoices)

    class Meta:
        abstract = True


class Dropdown(BaseModel):
    label = models.CharField(max_length=200)
    parent: models.ForeignKey[Dropdown | None] = models.ForeignKey(
        "self", on_delete=models.DO_NOTHING, null=True
    )
