from django.contrib import admin
from .models import Tag, Profile, Task

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'user')
    search_fields = ('name', 'user__username')
    list_filter = ('user',)

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'avatar_color', 'created_at')
    search_fields = ('user__username', 'bio')
    list_filter = ('avatar_color',)

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'status', 'priority', 'due_date', 'created_at')
    list_filter = ('status', 'priority', 'due_date')
    search_fields = ('title', 'description', 'user__username')
    filter_horizontal = ('tags',)
    date_hierarchy = 'due_date'
    ordering = ('due_date', '-priority')
