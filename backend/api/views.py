from __future__ import annotations

import math
from datetime import date

from django.contrib.auth import authenticate, get_user_model
from django.utils import timezone
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import NoteItem, TaskItem, TodoItem

User = get_user_model()

TASK_CATEGORIES = {"work", "personal", "shopping", "health"}


def _now_ms() -> int:
    return int(timezone.now().timestamp() * 1000)


def _as_int(value, default: int) -> int:
    if isinstance(value, bool):
        return default
    if isinstance(value, int):
        return value
    if isinstance(value, float) and math.isfinite(value):
        return int(value)
    return default


def _as_optional_int(value):
    if value is None:
        return None
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, float) and math.isfinite(value):
        return int(value)
    return None


def _as_str(value, default: str = "") -> str:
    return value if isinstance(value, str) else default


def _as_date(value) -> date:
    if isinstance(value, str):
        try:
            return date.fromisoformat(value)
        except ValueError:
            pass
    return timezone.localdate()


class SignUpView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = _as_str(request.data.get("username", "")).strip()
        password = _as_str(request.data.get("password", ""))
        if not username:
            return Response({"detail": "username is required"}, status=400)
        if not password:
            return Response({"detail": "password is required"}, status=400)

        user = User.objects.filter(username__iexact=username).first()
        if user:
            authed = authenticate(request, username=user.username, password=password)
            if not authed:
                return Response({"detail": "Invalid credentials"}, status=400)
        else:
            user = User.objects.create_user(username=username, password=password)

        refresh = RefreshToken.for_user(user)
        return Response(
            {"tokens": {"access": str(refresh.access_token), "refresh": str(refresh)}},
            status=200,
        )


class SyncView(APIView):
    def post(self, request):
        payload_tasks = request.data.get("tasks", [])
        payload_notes = request.data.get("notes", [])
        if not isinstance(payload_tasks, list) or not isinstance(payload_notes, list):
            return Response({"detail": "Invalid payload"}, status=400)

        user = request.user

        self._sync_tasks(user, payload_tasks)
        self._sync_notes(user, payload_notes)

        tasks = TaskItem.objects.filter(user=user).order_by("-updated_at_ms", "-created_at_ms")
        notes = NoteItem.objects.filter(user=user).order_by("-updated_at_ms", "-created_at_ms")

        return Response(
            {
                "tasks": [
                    {
                        "id": t.client_id,
                        "title": t.title,
                        "time": t.time,
                        "categoryId": t.category_id,
                        "done": t.done,
                        "createdAt": t.created_at_ms,
                        "updatedAt": t.updated_at_ms,
                        "deletedAt": t.deleted_at_ms,
                        "scheduledFor": t.scheduled_for.isoformat(),
                        "durationMinutes": t.duration_minutes,
                        "timerEndsAt": t.timer_ends_at_ms,
                    }
                    for t in tasks
                ],
                "notes": [
                    {
                        "id": n.client_id,
                        "title": n.title,
                        "body": n.body,
                        "createdAt": n.created_at_ms,
                        "updatedAt": n.updated_at_ms,
                        "deletedAt": n.deleted_at_ms,
                    }
                    for n in notes
                ],
            }
        )

    def _sync_tasks(self, user, incoming: list[object]) -> None:
        normalized = []
        for raw in incoming:
            if not isinstance(raw, dict):
                continue
            cid = _as_str(raw.get("id", "")).strip()
            if not cid or cid.startswith("seed_"):
                continue
            title = _as_str(raw.get("title", "")).strip()
            time = _as_str(raw.get("time", "")).strip()
            category_id = _as_str(raw.get("categoryId", "")).strip() or "personal"
            if category_id not in TASK_CATEGORIES:
                category_id = "personal"
            created_at_ms = _as_int(raw.get("createdAt"), _now_ms())
            updated_at_ms = _as_int(raw.get("updatedAt"), created_at_ms)
            deleted_at_ms = _as_optional_int(raw.get("deletedAt"))
            scheduled_for = _as_date(raw.get("scheduledFor"))
            duration_minutes = max(1, _as_int(raw.get("durationMinutes"), 25))
            timer_ends_at_ms = _as_optional_int(raw.get("timerEndsAt"))
            done = bool(raw.get("done", False))

            normalized.append(
                {
                    "client_id": cid,
                    "title": title or "(untitled)",
                    "time": time or "00:00",
                    "category_id": category_id,
                    "done": done,
                    "created_at_ms": created_at_ms,
                    "updated_at_ms": updated_at_ms,
                    "deleted_at_ms": deleted_at_ms,
                    "scheduled_for": scheduled_for,
                    "duration_minutes": duration_minutes,
                    "timer_ends_at_ms": timer_ends_at_ms,
                }
            )

        if not normalized:
            return

        ids = [t["client_id"] for t in normalized]
        existing = {
            t.client_id: t for t in TaskItem.objects.filter(user=user, client_id__in=ids)
        }

        to_create = []
        to_update: list[TaskItem] = []

        for inc in normalized:
            current = existing.get(inc["client_id"])
            if not current:
                to_create.append(TaskItem(user=user, **inc))
                continue

            incoming_updated = inc["updated_at_ms"]
            incoming_deleted = inc["deleted_at_ms"] or 0
            existing_updated = current.updated_at_ms
            existing_deleted = current.deleted_at_ms or 0
            if incoming_updated > existing_updated or incoming_deleted > existing_deleted:
                current.title = inc["title"]
                current.time = inc["time"]
                current.category_id = inc["category_id"]
                current.done = inc["done"]
                current.created_at_ms = inc["created_at_ms"]
                current.updated_at_ms = inc["updated_at_ms"]
                current.deleted_at_ms = inc["deleted_at_ms"]
                current.scheduled_for = inc["scheduled_for"]
                current.duration_minutes = inc["duration_minutes"]
                current.timer_ends_at_ms = inc["timer_ends_at_ms"]
                to_update.append(current)

        if to_create:
            TaskItem.objects.bulk_create(to_create, ignore_conflicts=True)
        if to_update:
            TaskItem.objects.bulk_update(
                to_update,
                fields=[
                    "title",
                    "time",
                    "category_id",
                    "done",
                    "created_at_ms",
                    "updated_at_ms",
                    "deleted_at_ms",
                    "scheduled_for",
                    "duration_minutes",
                    "timer_ends_at_ms",
                ],
            )

    def _sync_notes(self, user, incoming: list[object]) -> None:
        normalized = []
        for raw in incoming:
            if not isinstance(raw, dict):
                continue
            cid = _as_str(raw.get("id", "")).strip()
            if not cid:
                continue
            title = _as_str(raw.get("title", "")).strip()
            body = _as_str(raw.get("body", ""))
            created_at_ms = _as_int(raw.get("createdAt"), _now_ms())
            updated_at_ms = _as_int(raw.get("updatedAt"), created_at_ms)
            deleted_at_ms = _as_optional_int(raw.get("deletedAt"))

            normalized.append(
                {
                    "client_id": cid,
                    "title": title or "(untitled)",
                    "body": body,
                    "created_at_ms": created_at_ms,
                    "updated_at_ms": updated_at_ms,
                    "deleted_at_ms": deleted_at_ms,
                }
            )

        if not normalized:
            return

        ids = [n["client_id"] for n in normalized]
        existing = {
            n.client_id: n for n in NoteItem.objects.filter(user=user, client_id__in=ids)
        }

        to_create = []
        to_update: list[NoteItem] = []

        for inc in normalized:
            current = existing.get(inc["client_id"])
            if not current:
                to_create.append(NoteItem(user=user, **inc))
                continue

            incoming_updated = inc["updated_at_ms"]
            incoming_deleted = inc["deleted_at_ms"] or 0
            existing_updated = current.updated_at_ms
            existing_deleted = current.deleted_at_ms or 0
            if incoming_updated > existing_updated or incoming_deleted > existing_deleted:
                current.title = inc["title"]
                current.body = inc["body"]
                current.created_at_ms = inc["created_at_ms"]
                current.updated_at_ms = inc["updated_at_ms"]
                current.deleted_at_ms = inc["deleted_at_ms"]
                to_update.append(current)

        if to_create:
            NoteItem.objects.bulk_create(to_create, ignore_conflicts=True)
        if to_update:
            NoteItem.objects.bulk_update(
                to_update,
                fields=[
                    "title",
                    "body",
                    "created_at_ms",
                    "updated_at_ms",
                    "deleted_at_ms",
                ],
            )


class TodosView(APIView):
    def get(self, request):
        qs = TodoItem.objects.filter(user=request.user).order_by("-updated_at_ms", "-id")
        return Response(
            [
                {
                    "id": t.id,
                    "title": t.title,
                    "done": t.done,
                    "createdAt": t.created_at_ms,
                    "updatedAt": t.updated_at_ms,
                }
                for t in qs
            ]
        )

    def post(self, request):
        title = _as_str(request.data.get("title", "")).strip()
        if not title:
            return Response({"detail": "title is required"}, status=400)
        now_ms = _now_ms()
        todo = TodoItem.objects.create(
            user=request.user,
            title=title,
            done=bool(request.data.get("done", False)),
            created_at_ms=_as_int(request.data.get("createdAt"), now_ms),
            updated_at_ms=_as_int(request.data.get("updatedAt"), now_ms),
        )
        return Response(
            {
                "id": todo.id,
                "title": todo.title,
                "done": todo.done,
                "createdAt": todo.created_at_ms,
                "updatedAt": todo.updated_at_ms,
            },
            status=201,
        )
