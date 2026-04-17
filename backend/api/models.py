from __future__ import annotations

from django.conf import settings
from django.db import models


class TaskItem(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    client_id = models.CharField(max_length=64)

    title = models.CharField(max_length=200)
    time = models.CharField(max_length=32)
    category_id = models.CharField(max_length=32)
    done = models.BooleanField(default=False)

    created_at_ms = models.BigIntegerField()
    updated_at_ms = models.BigIntegerField()
    deleted_at_ms = models.BigIntegerField(null=True, blank=True)

    scheduled_for = models.DateField()
    duration_minutes = models.IntegerField(default=25)
    timer_ends_at_ms = models.BigIntegerField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "client_id"], name="uniq_task_user_client_id")
        ]


class NoteItem(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    client_id = models.CharField(max_length=64)

    title = models.CharField(max_length=200)
    body = models.TextField(blank=True)

    created_at_ms = models.BigIntegerField()
    updated_at_ms = models.BigIntegerField()
    deleted_at_ms = models.BigIntegerField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "client_id"], name="uniq_note_user_client_id")
        ]


class TodoItem(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    done = models.BooleanField(default=False)
    created_at_ms = models.BigIntegerField()
    updated_at_ms = models.BigIntegerField()

    class Meta:
        indexes = [models.Index(fields=["user", "-updated_at_ms"])]
