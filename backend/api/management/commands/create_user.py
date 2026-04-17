from __future__ import annotations

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Create a user (optionally admin) non-interactively."

    def add_arguments(self, parser):
        parser.add_argument("--username", required=True)
        parser.add_argument("--password", required=True)
        parser.add_argument("--superuser", action="store_true", default=False)
        parser.add_argument("--update", action="store_true", default=False)

    def handle(self, *args, **opts):
        username = (opts["username"] or "").strip()
        password = opts["password"] or ""
        make_super = bool(opts["superuser"])
        allow_update = bool(opts["update"])

        if not username:
            raise CommandError("--username is required")
        if not password:
            raise CommandError("--password is required")

        User = get_user_model()
        existing = User.objects.filter(username__iexact=username).first()
        if existing and not allow_update:
            raise CommandError("User already exists. Re-run with --update to reset password/flags.")

        if existing:
            user = existing
            user.username = username
        else:
            user = User(username=username)

        user.set_password(password)
        if make_super:
            user.is_staff = True
            user.is_superuser = True
        user.save()

        self.stdout.write(self.style.SUCCESS(f"OK: created/updated user '{username}'"))

