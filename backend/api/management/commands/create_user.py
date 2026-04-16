from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from api.models import Profile


class Command(BaseCommand):
  help = 'Create or update a Django user (and profile).'

  def add_arguments(self, parser):
    parser.add_argument('--username', default='xedom-todo-backend')
    parser.add_argument('--password', default='12345678')

  def handle(self, *args, **options):
    username = (options.get('username') or '').strip()
    password = options.get('password') or ''

    if not username:
      self.stderr.write(self.style.ERROR('Username is required.'))
      return
    if len(password) < 4:
      self.stderr.write(self.style.ERROR('Password must be at least 4 characters.'))
      return

    user, created = User.objects.get_or_create(username=username)
    user.set_password(password)
    user.save()

    Profile.objects.get_or_create(user=user, defaults={'display_name': username, 'updated_at_ms': 0})

    if created:
      self.stdout.write(self.style.SUCCESS(f'Created user: {username}'))
    else:
      self.stdout.write(self.style.SUCCESS(f'Updated user password: {username}'))

