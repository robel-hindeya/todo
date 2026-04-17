from django.contrib import admin

from .models import NoteItem, TaskItem

admin.site.register(TaskItem)
admin.site.register(NoteItem)

