from django.contrib import admin
from .models import Complaint

class ComplaintAdmin(admin.ModelAdmin):
    list_display = ['subject', 'category', 'status', 'priority', 'submitted_by', 'assigned_to', 'created_at']
    list_filter = ['status', 'category', 'priority']
    search_fields = ['subject', 'description', 'resolution']

admin.site.register(Complaint, ComplaintAdmin)
