from django.db import models

from modules.core.models.base import BaseModel


class Tenant(BaseModel):
    """An institution (college / campus) whose data is isolated from the others."""

    name = models.CharField(max_length=200)
    code = models.SlugField(max_length=30, unique=True)

    def __str__(self) -> str:
        return self.name
