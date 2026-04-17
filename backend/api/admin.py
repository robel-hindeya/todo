from django.contrib import admin

from .models import NoteItem, TaskItem, TodoItem

admin.site.register(TaskItem)
admin.site.register(NoteItem)
admin.site.register(TodoItem)
