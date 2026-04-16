from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
  initial = True

  dependencies = [
    migrations.swappable_dependency(settings.AUTH_USER_MODEL),
  ]

  operations = [
    migrations.CreateModel(
      name='Profile',
      fields=[
        ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
        ('display_name', models.CharField(blank=True, max_length=120)),
        ('gender', models.CharField(blank=True, choices=[('male', 'Male'), ('female', 'Female'), ('other', 'Other')], max_length=16)),
        ('bio', models.TextField(blank=True)),
        ('avatar', models.ImageField(blank=True, null=True, upload_to='avatars/')),
        ('updated_at_ms', models.BigIntegerField(default=0)),
        ('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='profile', to=settings.AUTH_USER_MODEL)),
      ],
    ),
    migrations.CreateModel(
      name='Note',
      fields=[
        ('id', models.CharField(max_length=80, primary_key=True, serialize=False)),
        ('title', models.CharField(blank=True, max_length=200)),
        ('body', models.TextField(blank=True)),
        ('created_at_ms', models.BigIntegerField()),
        ('updated_at_ms', models.BigIntegerField()),
        ('deleted_at_ms', models.BigIntegerField(blank=True, null=True)),
        ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='notes', to=settings.AUTH_USER_MODEL)),
      ],
    ),
    migrations.CreateModel(
      name='Task',
      fields=[
        ('id', models.CharField(max_length=80, primary_key=True, serialize=False)),
        ('title', models.CharField(max_length=200)),
        ('time', models.CharField(max_length=30)),
        ('category_id', models.CharField(max_length=32)),
        ('done', models.BooleanField(default=False)),
        ('created_at_ms', models.BigIntegerField()),
        ('updated_at_ms', models.BigIntegerField()),
        ('deleted_at_ms', models.BigIntegerField(blank=True, null=True)),
        ('scheduled_for', models.DateField()),
        ('duration_minutes', models.IntegerField(default=25)),
        ('timer_ends_at_ms', models.BigIntegerField(blank=True, null=True)),
        ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='tasks', to=settings.AUTH_USER_MODEL)),
      ],
    ),
    migrations.AddIndex(model_name='task', index=models.Index(fields=['user', 'updated_at_ms'], name='api_task_user_id_0e6380_idx')),
    migrations.AddIndex(model_name='task', index=models.Index(fields=['user', 'deleted_at_ms'], name='api_task_user_id_0c4e28_idx')),
    migrations.AddIndex(model_name='task', index=models.Index(fields=['user', 'scheduled_for'], name='api_task_user_id_71f6fa_idx')),
    migrations.AddIndex(model_name='note', index=models.Index(fields=['user', 'updated_at_ms'], name='api_note_user_id_1b3191_idx')),
    migrations.AddIndex(model_name='note', index=models.Index(fields=['user', 'deleted_at_ms'], name='api_note_user_id_316b62_idx')),
  ]

