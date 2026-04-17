from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("auth", "0012_alter_user_first_name_max_length"),
    ]

    operations = [
        migrations.CreateModel(
            name="NoteItem",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("client_id", models.CharField(max_length=64)),
                ("title", models.CharField(max_length=200)),
                ("body", models.TextField(blank=True)),
                ("created_at_ms", models.BigIntegerField()),
                ("updated_at_ms", models.BigIntegerField()),
                ("deleted_at_ms", models.BigIntegerField(blank=True, null=True)),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="auth.user")),
            ],
            options={
                "constraints": [models.UniqueConstraint(fields=("user", "client_id"), name="uniq_note_user_client_id")],
            },
        ),
        migrations.CreateModel(
            name="TaskItem",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("client_id", models.CharField(max_length=64)),
                ("title", models.CharField(max_length=200)),
                ("time", models.CharField(max_length=32)),
                ("category_id", models.CharField(max_length=32)),
                ("done", models.BooleanField(default=False)),
                ("created_at_ms", models.BigIntegerField()),
                ("updated_at_ms", models.BigIntegerField()),
                ("deleted_at_ms", models.BigIntegerField(blank=True, null=True)),
                ("scheduled_for", models.DateField()),
                ("duration_minutes", models.IntegerField(default=25)),
                ("timer_ends_at_ms", models.BigIntegerField(blank=True, null=True)),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="auth.user")),
            ],
            options={
                "constraints": [models.UniqueConstraint(fields=("user", "client_id"), name="uniq_task_user_client_id")],
            },
        ),
    ]
