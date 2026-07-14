from django.contrib import admin
from .models import TimetableEntry

class TimetableEntryAdmin(admin.ModelAdmin):
    list_display = ['department', 'semester', 'section', 'day', 'period', 'subject', 'faculty', 'room']
    list_filter = ['day', 'department', 'semester', 'section']
    search_fields = ['subject', 'room', 'faculty__username']

admin.site.register(TimetableEntry, TimetableEntryAdmin)
