from django.conf import settings
from django.db import models


class Profile(models.Model):
  GENDER_CHOICES = (
    ('male', 'Male'),
    ('female', 'Female'),
    ('other', 'Other'),
  )

  user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
  display_name = models.CharField(max_length=120, blank=True)
  gender = models.CharField(max_length=16, blank=True, choices=GENDER_CHOICES)
  bio = models.TextField(blank=True)
  avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
  updated_at_ms = models.BigIntegerField(default=0)

  def __str__(self) -> str:
    return f'Profile<{self.user_id}>'


class Task(models.Model):
  id = models.CharField(max_length=80, primary_key=True)
  user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tasks')

  title = models.CharField(max_length=200)
  time = models.CharField(max_length=30)
  category_id = models.CharField(max_length=32)
  done = models.BooleanField(default=False)

  created_at_ms = models.BigIntegerField()
  updated_at_ms = models.BigIntegerField()
  deleted_at_ms = models.BigIntegerField(null=True, blank=True)

  scheduled_for = models.DateField()
  duration_minutes = models.IntegerField(default=25)
  timer_ends_at_ms = models.BigIntegerField(null=True, blank=True)

  class Meta:
    indexes = [
      models.Index(fields=['user', 'updated_at_ms']),
      models.Index(fields=['user', 'deleted_at_ms']),
      models.Index(fields=['user', 'scheduled_for']),
    ]

  def __str__(self) -> str:
    return f'Task<{self.id}>'


class Note(models.Model):
  id = models.CharField(max_length=80, primary_key=True)
  user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notes')

  title = models.CharField(max_length=200, blank=True)
  body = models.TextField(blank=True)

  created_at_ms = models.BigIntegerField()
  updated_at_ms = models.BigIntegerField()
  deleted_at_ms = models.BigIntegerField(null=True, blank=True)

  class Meta:
    indexes = [
      models.Index(fields=['user', 'updated_at_ms']),
      models.Index(fields=['user', 'deleted_at_ms']),
    ]

  def __str__(self) -> str:
    return f'Note<{self.id}>'

