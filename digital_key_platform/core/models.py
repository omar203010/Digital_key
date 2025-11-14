import uuid

from django.db import models


class UUIDPrimaryKeyModel(models.Model):
    """
    Abstract base model that provides a UUID primary key.

    Using UUIDs instead of incremental integers offers better security for
    public-facing identifiers (e.g. reservation tokens).
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        abstract = True


class TimeStampedModel(models.Model):
    """Adds ``created_at`` and ``updated_at`` fields."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class BaseModel(UUIDPrimaryKeyModel, TimeStampedModel):
    """Convenience abstract base model combining UUID + timestamp fields."""

    class Meta:
        abstract = True

