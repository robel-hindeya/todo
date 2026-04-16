from django.contrib import admin

from .models import Note, Profile, Task

admin.site.register(Profile)
admin.site.register(Task)
admin.site.register(Note)

