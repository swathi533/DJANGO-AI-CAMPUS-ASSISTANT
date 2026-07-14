from django.contrib import admin
from .models import Announcement

class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'priority', 'is_pinned', 'is_active', 'created_by', 'created_at']
    list_filter = ['category', 'priority', 'is_pinned', 'is_active']
    search_fields = ['title', 'content', 'created_by__username']

admin.site.register(Announcement, AnnouncementAdmin)
